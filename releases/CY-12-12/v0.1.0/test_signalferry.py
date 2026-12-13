# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from signalferry import CREDIT, convert, ns_timestamp, parse

ROOT=Path(__file__).resolve().parent
CMD=[sys.executable,str(ROOT/"signalferry.py")]
RAW="<165>1 2026-12-13T09:20:01.123456+01:00 relay-a.example.test app 41 TEST [sample@32473 trace=\"demo\" bracket=\"item\\]\"] Healthy application event\n<14>1 2026-12-13T08:20:02Z relay-a.example.test app - INFO [meta count=\"2\"][origin region=\"local\"] Session metadata\n<11>1 - - gateway - - - Sample error with no recorded time\n".encode()

class SignalTests(unittest.TestCase):
    def test_two_resource_groups(self):
        out,e=convert(io.BytesIO(RAW))
        self.assertFalse(e)
        self.assertEqual([len(r["scopeLogs"][0]["logRecords"]) for r in out["resourceLogs"]],[2,1])
        self.assertEqual(out["resourceLogs"][1]["resource"]["attributes"],[])

    def test_offset_microseconds(self):
        self.assertEqual(ns_timestamp("1970-01-01T01:00:01.123456+01:00"),"1123456000")

    def test_unsupported_dates(self):
        for v in ("1970-01-01T01:00:01+00:60","1969-12-31T00:00:00Z","1970-01-01T00:00:00Z"):
            with self.subTest(v=v),self.assertRaises(ValueError):
                ns_timestamp(v)

    def test_nil_time(self):
        _,record=parse("<11>1 - - svc - - - Sample")
        self.assertNotIn("timeUnixNano",record)
        self.assertEqual(record["severityNumber"],17)

    def test_escaped_structured_data(self):
        _,r=parse(RAW.decode().splitlines()[0])
        a=next(i["value"]["kvlistValue"]["values"][0] for i in r["attributes"] if i["key"]=="syslog.structured_data")
        self.assertEqual(a["value"]["kvlistValue"]["values"][1]["value"]["stringValue"],"item]")

    def test_adjacent_elements(self):
        _,r=parse(RAW.decode().splitlines()[1])
        a=next(i["value"]["kvlistValue"]["values"] for i in r["attributes"] if i["key"]=="syslog.structured_data")
        self.assertEqual([v["key"] for v in a],["meta","origin"])

    def test_duplicate_element(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            parse("<11>1 - - svc - - [a][a] sample")

    def test_rfc3164_rejected(self):
        with self.assertRaisesRegex(ValueError,"header"):
            parse("<11>Dec 13 09:42:00 app: sample")

    def test_overlong_physical_line(self):
        with self.assertRaisesRegex(ValueError,"64 KiB"):
            convert(io.BytesIO(b"a"*65537+b"\n"),skip=True)

    def test_strict_actual_cli(self):
        r=subprocess.run(CMD+["-"],input=RAW+b"malformed\n",capture_output=True)
        self.assertEqual((r.returncode,r.stdout),(2,b""))
        self.assertIn(b"line 4",r.stderr)

    def test_skip_actual_cli(self):
        r=subprocess.run(CMD+["-","--on-error","skip"],input=RAW+b"\xff\n",capture_output=True)
        self.assertEqual(r.returncode,3)
        self.assertIn(CREDIT.encode(),r.stderr)
        self.assertEqual(json.loads(r.stdout),convert(io.BytesIO(RAW))[0])
        self.assertIn(b'"skipped_records": 1',r.stderr)

    def test_10k_records(self):
        out,errors=convert(io.BytesIO((RAW.splitlines()[0]+b"\n")*10000))
        self.assertEqual(len(out["resourceLogs"][0]["scopeLogs"][0]["logRecords"]),10000)
        self.assertFalse(errors)
