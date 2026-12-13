import csv
from datetime import timedelta
import hashlib
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import unittest

import shiftledger as s

ROOT=Path(__file__).parent
BASE=(ROOT/"example.json").read_bytes()


class Tests(unittest.TestCase):
    def audit(self,d):
        return s.audit(json.dumps(d).encode())

    def test_exact_example(self):
        d=s.audit(BASE)
        self.assertEqual(d,json.loads((ROOT/"example-report.json").read_bytes()))
        self.assertEqual(d["plan_sha256"],hashlib.sha256(BASE).hexdigest())
        self.assertEqual(d["coverage_gaps"][0]["start"],"2026-12-13T12:00:00Z")
        issue=d["ticket_issues"][0]
        self.assertEqual(issue["issues"],["owner_off_duty"])
        self.assertEqual(issue["escalation"][0]["person"],"P-1")

    def test_half_open_contiguous(self):
        d=json.loads(BASE)
        d["shifts"][1]["start"]="2026-12-13T07:00:00-05:00"
        d["tickets"][0]["owner"]="A-2"
        self.assertTrue(self.audit(d)["pass"])

    def test_do_not_double_count_person(self):
        d=json.loads(BASE)
        d["coverage"][0]["min_on_duty"]=2
        d["shifts"].insert(1,d["shifts"][0])
        self.assertEqual(self.audit(d)["coverage_gaps"][0]["on_duty"],1)

    def test_outside_shift_not_counted(self):
        d=json.loads(BASE); d["shifts"]=d["shifts"][2:]
        out=self.audit(d)
        self.assertEqual(out["coverage_gaps"][0]["start"],d["start"])
        self.assertEqual(out["coverage_gaps"][0]["end"],d["end"])
        self.assertFalse(out["escalation_gaps"])

    def test_different_team_not_owner_cover(self):
        d=json.loads(BASE)
        d["tickets"][0]["owner"]="P-1"
        self.assertIn("owner_off_duty",self.audit(d)["ticket_issues"][0]["issues"])

    def test_unassigned_and_due_and_no_route(self):
        d=json.loads(BASE);d["shifts"]=d["shifts"][:2]
        d["tickets"][0]["owner"]=None
        d["tickets"][0]["due"]=d["check_at"]
        out=self.audit(d)
        self.assertEqual(out["ticket_issues"][0]["issues"],["unassigned","due_or_overdue","no_escalation_contact"])
        self.assertEqual(len(out["escalation_gaps"]),1)

    def test_resolved_ticket_no_issue(self):
        d=json.loads(BASE);d["tickets"][0]["state"]="resolved"
        self.assertEqual(self.audit(d)["ticket_issues"],[])

    def test_bad_rows(self):
        for field,val in (("min_on_duty",True),("min_on_duty",-1),("team","=bad")):
            with self.subTest(field=field,val=val),self.assertRaises(ValueError):
                d=json.loads(BASE);d["coverage"][0][field]=val;self.audit(d)
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            s.audit(b'{"start":"a","start":"b"}')

    def test_bad_times(self):
        d=json.loads(BASE);d["start"]="2026-12-13T08:00:00"
        with self.assertRaises(ValueError):
            self.audit(d)
        d=json.loads(BASE);d["check_at"]=d["end"]
        with self.assertRaises(ValueError):
            self.audit(d)

    def test_unknown_priority(self):
        d=json.loads(BASE);d["tickets"][0]["priority"]="unknown"
        with self.assertRaises(ValueError):
            self.audit(d)

    def test_sweep_exact_with_many_shifts(self):
        start=s.stamp("2026-12-13T00:00:00Z")
        a=[(start+timedelta(minutes=i),start+timedelta(minutes=i+1),f"P-{i}") for i in range(10000)]
        self.assertEqual(s.gaps(a,start,start+timedelta(minutes=10000),1),[])
        hole=start+timedelta(minutes=537)
        self.assertEqual(s.gaps(a[:537]+a[538:],start,start+timedelta(minutes=10000),1),[(hole,hole+timedelta(minutes=1),0)])

    def test_cli_csv_and_credit(self):
        p=subprocess.run([sys.executable,"shiftledger.py","example.json","--format","csv"],capture_output=True,text=True)
        self.assertEqual(p.returncode,1)
        self.assertIn(s.CREDIT,p.stderr)
        rows=list(csv.DictReader(StringIO(p.stdout)))
        self.assertEqual([r["kind"] for r in rows],["coverage","ticket"])

    def test_cli_bad_file(self):
        p=subprocess.run([sys.executable,"shiftledger.py","no-file.json"],capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
