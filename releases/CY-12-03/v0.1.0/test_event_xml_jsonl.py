# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.parsers import expat

from event_xml_jsonl import CREDIT, convert

ROOT=Path(__file__).resolve().parent
CLI=ROOT/"event_xml_jsonl.py"
EXAMPLE=ROOT/"example.xml"
EVENT="<Event><System><EventID>100</EventID></System></Event>"


def result(raw):
    out=io.StringIO()
    count=convert(io.BytesIO(raw),out)
    return count,[json.loads(line) for line in out.getvalue().splitlines()]


class ConvertTests(unittest.TestCase):
    def test_sample_and_order(self):
        count, rows=result(EXAMPLE.read_bytes())
        self.assertEqual(count,2)
        self.assertEqual([r["event_id"] for r in rows],[100,101])
        self.assertEqual([r["record_id"] for r in rows],[701,702])
        self.assertEqual(rows[0]["timestamp"],"2026-12-12T10:00:00.1234567Z")

    def test_preserves_duplicate_fields_and_namespace(self):
        _,rows=result(EXAMPLE.read_bytes())
        self.assertEqual([d["text"] for d in rows[0]["payload"][0]["children"]],["Completed","Alpha","Beta"])
        self.assertEqual(rows[1]["payload"][0]["children"][0]["name"],"{urn:demo}Finished")

    def test_single_event_and_missing_optional_fields(self):
        count,rows=result(EVENT.encode())
        self.assertEqual(count,1)
        self.assertIsNone(rows[0]["timestamp"])

    def test_utf16_and_unicode(self):
        _,rows=result(EVENT.replace("<System>","<System><Computer>café</Computer>").encode("utf-16"))
        self.assertEqual(rows[0]["computer"],"café")

    def test_empty_wrapper(self):
        self.assertEqual(result(b"<Events/>"),(0,[]))

    def test_many_events_across_read_buffers(self):
        count,rows=result(("<Events>"+EVENT*2400+"</Events>").encode())
        self.assertEqual(count,2400)
        self.assertEqual(rows[-1]["event_id"],100)

    def test_rejects_doctype(self):
        with self.assertRaisesRegex(ValueError,"DOCTYPE"):
            result(("<!DOCTYPE Event>"+EVENT).encode())

    def test_rejects_invalid_event_layout_and_integer(self):
        for raw in (b"<foo/>",b"<Events><Other/></Events>",b"<Event/>",
                    b"<Event><System/><System/></Event>",EVENT.replace("100","invalid").encode()):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                result(raw)

    def test_rejects_truncated_xml(self):
        with self.assertRaises(expat.ExpatError):
            result(b"<Events><Event>")

    def test_cli_writes_file_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp,"converted.jsonl")
            cmd=[sys.executable,str(CLI),str(EXAMPLE),"--output",str(out)]
            first=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(first.returncode,0,first.stderr)
            self.assertEqual(first.stdout,"")
            self.assertEqual(first.stderr.splitlines(),[CREDIT,"Converted 2 event(s)."])
            prior=out.read_bytes()
            self.assertEqual(len(prior.splitlines()),2)
            again=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(again.returncode,2)
            self.assertEqual(out.read_bytes(),prior)
            self.assertEqual(list(Path(tmp).iterdir()),[out])

    def test_cli_failed_parse_leaves_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad=Path(tmp,"bad.xml")
            out=Path(tmp,"converted.jsonl")
            bad.write_text("<Events>"+EVENT+"<Event>",encoding="utf-8")
            p=subprocess.run([sys.executable,str(CLI),str(bad),"--output",str(out)],capture_output=True,text=True)
            self.assertEqual(p.returncode,2)
            self.assertFalse(out.exists())
            self.assertEqual(list(Path(tmp).iterdir()),[bad])
