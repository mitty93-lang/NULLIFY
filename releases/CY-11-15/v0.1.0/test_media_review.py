# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json,subprocess,sys,unittest
from pathlib import Path
from media_review import CREDIT,review
def rec(**kw):
    return dict(dict(asset_id="A",method="purge",performed_on="2026-12-01",operator="test",verifier="test2",verification_reference="R",verification_result="pass",disposition="retired"),**kw)
def run(rows):
    return review({"assets":["A"],"records":rows})
class Checks(unittest.TestCase):
    def test_complete(self): self.assertEqual(run([rec()])["needs_review"],0)
    def test_missing_record(self): self.assertIn("missing_record",run([])["results"][0]["issues"])
    def test_unexpected(self): self.assertIn("unexpected_asset",run([rec(asset_id="B")])["results"][1]["issues"])
    def test_verification_fail(self): self.assertIn("verification_fail",run([rec(verification_result="fail")])["results"][0]["issues"])
    def test_validation(self):
        issues=run([rec(method=[],performed_on="2026-02-30",operator="")])["results"][0]["issues"]
        self.assertEqual(issues,["invalid_method","invalid_date","missing_operator"])
    def test_duplicate_asset(self):
        with self.assertRaisesRegex(ValueError,"duplicate"): review({"assets":["A","A"],"records":[]})
    def test_duplicate_record(self):
        with self.assertRaisesRegex(ValueError,"duplicate"): run([rec(),rec()])
    def test_cli(self):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name("media_review.py")),"example.json"],text=True,capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertIn(CREDIT,p.stderr)
        self.assertEqual(json.loads(p.stdout)["needs_review"],1)
if __name__=="__main__":unittest.main()
