# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from datetime import date
from evidence_review import CREDIT, date_value, review, unique_keys

ROOT=Path(__file__).resolve().parent
ASOF=date(2026,12,12)
BASE=json.loads((ROOT/"example.json").read_text())

class TestEvidence(unittest.TestCase):
    def test_fixture_hits_all_four_states(self):
        self.assertEqual(review(BASE,ASOF,7)["summary"],{"current":1,"due_soon":1,"stale":1,"missing":1})
    def test_latest_evidence_and_stable_order(self):
        r=review(BASE,ASOF,7)["controls"]
        self.assertEqual([x["control_id"] for x in r],["AC-01","AC-02","AC-03","AC-04"])
        self.assertEqual(r[0]["latest_evidence_id"],"E-01B")
    def test_threshold_is_inclusive(self):
        r=review({"controls":[{"id":"A","max_age_days":7}],"evidence":[{"id":"E","control_id":"A","observed_on":"2026-12-05"}]},ASOF,0)
        self.assertEqual(r["controls"][0]["status"],"due_soon")
        self.assertEqual(r["controls"][0]["days_remaining"],0)
    def test_unmapped_evidence(self):
        x=copy.deepcopy(BASE);x["evidence"][0]["control_id"]="other"
        with self.assertRaisesRegex(ValueError,"unknown control"):review(x,ASOF,7)
    def test_future_observations(self):
        x=copy.deepcopy(BASE);x["evidence"][0]["observed_on"]="2026-12-13"
        with self.assertRaisesRegex(ValueError,"future"):review(x,ASOF,7)
    def test_duplicate_evidence_or_control(self):
        for field in ("evidence","controls"):
            x=copy.deepcopy(BASE);x[field].append(x[field][0])
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"duplicate"):review(x,ASOF,7)
    def test_reject_boolean_age_and_bad_window(self):
        x=copy.deepcopy(BASE);x["controls"][0]["max_age_days"]=True
        with self.assertRaises(ValueError):review(x,ASOF,7)
        with self.assertRaises(ValueError):review(BASE,ASOF,-1)
    def test_input_date_and_duplicate_json_keys(self):
        with self.assertRaises(ValueError):date_value("20261212")
        with self.assertRaisesRegex(ValueError,"duplicate JSON"):json.loads('{"x":1,"x":2}',object_pairs_hook=unique_keys)
    def test_cli_credits_and_emits_json(self):
        p=subprocess.run([sys.executable,str(ROOT/"evidence_review.py"),str(ROOT/"example.json"),"--as-of","2026-12-12"],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertIn(CREDIT,p.stderr)
        self.assertEqual(json.loads(p.stdout)["summary"]["missing"],1)
    def test_cli_invalid_input_nonzero(self):
        p=subprocess.run([sys.executable,str(ROOT/"evidence_review.py"),str(ROOT/"example.json"),"--as-of","bad"],capture_output=True,text=True)
        self.assertEqual(p.returncode,2);self.assertIn(CREDIT,p.stderr);self.assertFalse(p.stdout)
if __name__=="__main__":
    unittest.main()
