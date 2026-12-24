# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from course_weave import day, report

ROOT=Path(__file__).resolve().parent
ASOF=day("2026-12-13")
class Tests(unittest.TestCase):
    def calc(self, entries, roster="learner-1,analyst\n", asof=ASOF):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            (p/"roster.csv").write_text("person_id,role_id\n"+roster)
            (p/"transcript.csv").write_text("person_id,course_id,version,completed_on,score\n"+entries)
            return report(ROOT/"example-curriculum.json",p/"roster.csv",p/"transcript.csv",asof)
    def course(self,entries):
        return self.calc(entries)["participants"][0]["curriculum"]["privacy-01"]
    def test_current(self):
        r=self.course("learner-1,privacy-01,v1,2026-12-01,75\n")
        self.assertEqual((r["status"],r["estimated_minutes"]),("current",0))
    def test_exact_expiry(self):
        r=self.course("learner-1,privacy-01,v1,2026-06-16,100\n")
        self.assertEqual(r["status"],"renew")
    def test_failed(self):
        self.assertEqual(self.course("learner-1,privacy-01,v1,2026-12-01,74\n")["status"],"reassess")
    def test_wrong_version(self):
        self.assertEqual(self.course("learner-1,privacy-01,v0,2026-12-01,95\n")["status"],"update_version")
    def test_missing(self):
        self.assertEqual(self.course("")["status"],"assign")
    def test_future(self):
        r=self.calc("learner-1,privacy-01,v1,2026-12-14,95\n")
        self.assertEqual(r["ignored_transcript_rows"],1)
        self.assertEqual(r["participants"][0]["curriculum"]["privacy-01"]["status"],"assign")
    def test_later_failed_retest_keeps_valid_pass(self):
        r=self.course("learner-1,privacy-01,v1,2026-10-01,92\nlearner-1,privacy-01,v1,2026-11-25,40\n")
        self.assertEqual((r["status"],r["score"]),("current",92))
    def test_multi_role_work_dedup_and_summary(self):
        r=self.calc("","learner-1,analyst\nlearner-1,reviewer\n")
        self.assertEqual(r["participants"][0]["estimated_minutes"],75)
        self.assertEqual(r["roles"]["analyst"]["course_requirements"],2)
        self.assertEqual(r["roles"]["reviewer"]["course_requirements"],1)
    def test_bad_roster(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.calc("","learner-1,analyst\nlearner-1,analyst\n")
    def test_bad_score(self):
        for v in ("nan","101","101.0"):
            with self.subTest(v=v),self.assertRaises(ValueError):
                self.calc(f"learner-1,privacy-01,v1,2026-12-01,{v}\n")
    def test_bad_date(self):
        with self.assertRaises(ValueError): self.calc("learner-1,privacy-01,v1,2026-02-30,80\n")
    def test_cli_matches_expected(self):
        r=subprocess.run([sys.executable,str(ROOT/"course_weave.py"),str(ROOT/"example-curriculum.json"),
            str(ROOT/"example-roster.csv"),str(ROOT/"example-transcript.csv"),"--as-of","2026-12-13"],
            check=True,capture_output=True,text=True)
        self.assertEqual(json.loads(r.stdout),json.loads((ROOT/"example-result.json").read_text()))
        self.assertIn("Adam Joseph Rivers",r.stderr)
    def test_ten_thousand_people(self):
        rs="".join(f"learner-{i},reviewer\n" for i in range(10000))
        ts="".join(f"learner-{i},privacy-01,v1,2026-11-25,85\n" for i in range(10000))
        r=self.calc(ts,rs)
        self.assertEqual(r["roles"]["reviewer"]["fully_current"],10000)
