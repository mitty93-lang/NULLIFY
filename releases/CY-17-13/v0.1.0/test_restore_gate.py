# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from restore_gate import CREDIT, evaluate, read

ROOT=Path(__file__).resolve().parent
DAY="2026-12-12T13:00:00Z"


class QualificationTests(unittest.TestCase):
    def setUp(self):
        self.policy=json.loads((ROOT/"policy.json").read_text())
        self.evidence=json.loads((ROOT/"rehearsals.json").read_text())

    def run_report(self, at=DAY):
        return evaluate(self.policy,self.evidence,at)

    def test_sample(self):
        r=self.run_report()
        self.assertEqual(r["counts"],{"meets_objectives":1,"review_required":3})
        self.assertEqual(r["assets"][1]["reasons"],["rto_exceeded","rpo_exceeded"])
        self.assertEqual(r["assets"][2]["reasons"],["no_compatible_rehearsal"])
        self.assertEqual(r["assets"][2]["incompatible_receipts"],1)

    def test_exact_thresholds(self):
        r=self.run_report()["assets"][0]
        self.assertEqual((r["restore_duration_seconds"],r["recovery_point_loss_seconds"]),(300,60))
        self.assertEqual(r["status"],"meets_objectives")

    def test_stale(self):
        r=self.run_report("2026-12-12T13:05:01Z")["assets"][0]
        self.assertEqual(r["reasons"],["stale_rehearsal"])

    def test_newer_compatible_failure_wins(self):
        r=copy.deepcopy(self.evidence["rehearsals"][-1])
        r.update(asset="demo-a",exercise_id="ex-5",finished_at="2026-12-12T12:05:01Z")
        self.evidence["rehearsals"].append(r)
        self.assertIn("last_rehearsal_failed",self.run_report()["assets"][0]["reasons"])

    def test_newer_wrong_bundle_not_selected(self):
        r=copy.deepcopy(self.evidence["rehearsals"][0])
        r.update(exercise_id="ex-5",bundle_sha256="d"*64,finished_at="2026-12-12T12:58:00Z")
        self.evidence["rehearsals"].append(r)
        out=self.run_report()["assets"][0]
        self.assertEqual(out["exercise_id"],"ex-1")
        self.assertEqual(out["incompatible_receipts"],1)

    def test_ambiguous_latest(self):
        r=copy.deepcopy(self.evidence["rehearsals"][0]);r["exercise_id"]="ex-5"
        self.evidence["rehearsals"].append(r)
        expected=self.run_report()
        self.assertEqual(expected["assets"][0]["reasons"],["latest_rehearsal_ambiguous"])
        self.evidence["rehearsals"].reverse()
        self.assertEqual(self.run_report(),expected)

    def test_no_future_evidence(self):
        with self.assertRaises(ValueError):
            self.run_report("2026-12-12T12:04:59Z")

    def test_invalid_bounds_and_time(self):
        initial=copy.deepcopy(self.evidence)
        for k,v in (("restored_point_at","2026-12-12T12:00:01Z"),("finished_at","2026-12-11T12:00:00Z")):
            self.evidence=copy.deepcopy(initial);self.evidence["rehearsals"][0][k]=v
            with self.subTest(key=k),self.assertRaises(ValueError):
                self.run_report()

    def test_duplicates(self):
        self.evidence["rehearsals"]*=2
        with self.assertRaises(ValueError):
            self.run_report()

    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.json"; p.write_text('{"assets":[],"assets":[]}')
            with self.assertRaises(ValueError):
                read(p)

    def test_cli_and_gate(self):
        policy=ROOT/"policy.json"; evidence=ROOT/"rehearsals.json"
        cmd=[sys.executable,str(ROOT/"restore_gate.py"),str(policy),str(evidence),"--as-of",DAY]
        r=subprocess.run(cmd+["--require-qualified"],capture_output=True,text=True)
        self.assertEqual(r.returncode,3)
        self.assertIn(CREDIT,r.stderr)
        self.assertEqual(json.loads(r.stdout)["input_sha256"]["policy"],hashlib.sha256(policy.read_bytes()).hexdigest())
