import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from lock_sbom import generate, no_duplicates, sri

ROOT=Path(__file__).resolve().parent
EX=ROOT/"example-lock.json"
def fixture(): return json.loads(EX.read_bytes())


class Tests(unittest.TestCase):
    def test_scoped_purl(self):
        self.assertIn("pkg:npm/%40sample/result@0.4.0-alpha.1",[r["purl"] for r in generate(fixture())["components"]])

    def test_unique_slots(self):
        bom=generate(fixture())
        rows=bom["components"]
        self.assertEqual(len(rows),3)
        self.assertEqual(len({r["bom-ref"] for r in rows}),3)
        self.assertEqual(len({r["purl"] for r in rows}),2)
        self.assertEqual(bom["metadata"]["properties"][1]["value"],"2")

    def test_no_resolved_urls(self):
        self.assertNotIn("example.invalid",json.dumps(generate(fixture())))

    def test_lockfile_2(self):
        self.assertEqual(len(generate({**fixture(),"lockfileVersion":2})["components"]),3)

    def test_reject_bad_version(self):
        with self.assertRaisesRegex(ValueError,"lockfileVersion"):
            generate({**fixture(),"lockfileVersion":1})

    def test_integrity_reject_and_decode(self):
        proof=base64.b64encode(bytes(range(32))).decode()
        self.assertEqual(sri("sha256-"+proof+" sha512-invalid sha1-"+proof),
                         [{"alg":"SHA-256","content":bytes(range(32)).hex()}])

    def test_duplicate_json(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            json.loads('{"packages":{},"packages":{}}',object_pairs_hook=no_duplicates)

    def test_cli_deterministic_and_credit(self):
        args=[sys.executable,str(ROOT/"lock_sbom.py"),str(EX)]
        a=subprocess.run(args,capture_output=True,text=True,check=True)
        b=subprocess.run(args,capture_output=True,text=True,check=True)
        self.assertEqual(a.stdout,b.stdout)
        self.assertIn("Adam Joseph Rivers",a.stderr)
        self.assertEqual(json.loads(a.stdout),generate(fixture()))

    def test_cli_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.json"
            p.write_text('{"lockfileVersion":3,"packages":[]}')
            r=subprocess.run([sys.executable,str(ROOT/"lock_sbom.py"),str(p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertFalse(r.stdout)
