import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent
BASE=json.loads((ROOT/"example.json").read_text(encoding="utf-8"))

class CliTests(unittest.TestCase):
    def setUp(self):
        self.obj=copy.deepcopy(BASE)
    def run_cli(self,obj=None,raw=None):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"records.json"
            p.write_bytes(raw if raw is not None else json.dumps(obj).encode())
            return subprocess.run([sys.executable,str(ROOT/"retire_receipt.py"),str(p)],capture_output=True,text=True,timeout=20)
    def test_allow_reconciled(self):
        raw=json.dumps(self.obj).encode()
        proc=self.run_cli(raw=raw)
        self.assertEqual(proc.returncode,0,proc.stderr)
        report=json.loads(proc.stdout)
        self.assertEqual(report["ready_for_custodian_signoff"],1)
        self.assertEqual(report["input_sha256"],hashlib.sha256(raw).hexdigest())
    def test_missing_custody(self):
        self.obj["custody"]=[]
        proc=self.run_cli(self.obj)
        self.assertEqual(proc.returncode,1)
        self.assertIn("missing_receiver_handoff",proc.stdout)
    def test_broken_chain(self):
        self.obj["custody"][0]["transfers"][1]["sender"]="other"
        proc=self.run_cli(self.obj)
        self.assertEqual(proc.returncode,1)
        self.assertIn("broken_custody_chain",proc.stdout)
    def test_independence_and_pending(self):
        self.obj["reviews"][0].update(validator="qa",validation="pending")
        proc=self.run_cli(self.obj)
        self.assertEqual(proc.returncode,1)
        self.assertIn("reviewer_independence",proc.stdout)
        self.assertIn("validation_not_accepted",proc.stdout)
    def test_timeline_and_method(self):
        self.obj["reviews"][0].update(performed_at="2026-12-01T10:00:00Z",method="clear")
        proc=self.run_cli(self.obj)
        self.assertEqual(proc.returncode,1)
        self.assertIn("inconsistent_review_timeline",proc.stdout)
        self.assertIn("method_differs_from_approved_plan",proc.stdout)
    def test_unregistered_asset(self):
        self.obj["reviews"][0]["asset"]="ghost"
        self.assertEqual(self.run_cli(self.obj).returncode,2)
    def test_duplicate_asset(self):
        self.obj["assets"]*=2
        self.assertEqual(self.run_cli(self.obj).returncode,2)
    def test_duplicate_field(self):
        proc=self.run_cli(raw=b'{"batch":"a","batch":"b"}')
        self.assertEqual(proc.returncode,2)
        self.assertEqual(proc.stdout,"")
    def test_scale_2400(self):
        for k in ("assets","custody","reviews"):
            self.obj[k]=[dict(self.obj[k][0],asset="asset-%04d"%i) for i in range(2400)]
        proc=self.run_cli(self.obj)
        self.assertEqual(proc.returncode,0,proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["ready_for_custodian_signoff"],2400)

if __name__=="__main__":
    unittest.main()
