# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import cloud_timeline as c

ROOT=Path(__file__).parent
EX=ROOT/"example-events.jsonl"


class Tests(unittest.TestCase):
    def sample(self):return c.convert([EX.read_bytes()],"jsonl")

    def test_normalize_offset_and_ns_sort(self):
        rows=self.sample()["timed"]
        self.assertEqual([x["id"] for x in rows],["job-1","job-2"])
        self.assertEqual(rows[0]["time_utc"],"2026-12-13T01:02:03.000000001Z")

    def test_keep_untimed_separate(self):
        x=self.sample()
        self.assertEqual(x["untimed"][0]["id"],"job-3")
        self.assertIsNone(x["untimed"][0]["time_utc"])

    def test_no_payload_or_extensions(self):
        self.assertNotIn("example content",json.dumps(self.sample()))

    def test_exact_repeat_provenance(self):
        x=self.sample()
        self.assertEqual(x["input_occurrences"],4)
        self.assertEqual([r["record"] for r in x["timed"][1]["source_records"]],[1,3])

    def test_cross_source_identity_separate(self):
        b=EX.read_bytes().splitlines()[0]
        other=b.replace(b"/example/storage",b"/example/other")
        self.assertEqual(len(c.convert([b+b"\n"+other],"jsonl")["timed"]),2)

    def test_conflicting_repeat_is_not_silently_dropped(self):
        b=EX.read_bytes().splitlines()[0]
        other=b.replace(b"example content",b"another content")
        with self.assertRaisesRegex(ValueError,"conflicting"):c.convert([b+b"\n"+other],"jsonl")
        first=b.replace(b'"example content"',b'1.2345678901234567890123456')
        other=first.replace(b'123456',b'123455')
        with self.assertRaisesRegex(ValueError,"conflicting"):c.convert([first+b"\n"+other],"jsonl")

    def test_json_array_and_object(self):
        first=EX.read_bytes().splitlines()[0]
        self.assertEqual(c.convert([first],"json")["timed"][0]["id"],"job-2")
        self.assertEqual(c.convert([b"["+first+b"]"],"json")["input_occurrences"],1)

    def test_reject_invalid_offsets(self):
        for end in ("-00:00","+03:60","+24:00",""):
            with self.assertRaises(ValueError):c.event_time("2026-12-12T12:00:00"+end)

    def test_invalid_version_and_required_fields(self):
        for b in (b'{"specversion":"0.3"}',b'{"specversion":"1.0","source":"/example"}'):
            with self.assertRaises(ValueError):c.convert([b],"json")

    def test_size_limit(self):
        with self.assertRaisesRegex(ValueError,"4 MiB"):c.convert([b" "*(c.LIMIT+1)],"json")

    def test_nonfinite_and_duplicate_keys(self):
        for b in (b'{"specversion":"1.0","specversion":"1.0"}',b'{"data":NaN}'):
            with self.assertRaises(ValueError):c.convert([b],"json")

    def test_cli_and_hash(self):
        call=[sys.executable,str(ROOT/"cloud_timeline.py"),"--format","jsonl"]
        r=subprocess.run(call+[str(EX)],capture_output=True,check=True)
        self.assertIn(b"Adam Joseph Rivers",r.stderr)
        self.assertEqual(json.loads(r.stdout)["inputs_sha256"],[hashlib.sha256(EX.read_bytes()).hexdigest()])
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.jsonl";p.write_text(EX.read_text()+"{\n")
            r=subprocess.run(call+[str(p)],capture_output=True)
            self.assertEqual((r.returncode,r.stdout),(2,b""))
