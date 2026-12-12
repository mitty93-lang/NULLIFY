# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from datetime import date
from risk_review import review, CREDIT

HEADER="risk_id,owner,likelihood,impact,status,due_date\n"
NOW=date(2026,12,12)
def parse(rows):
    return review(io.StringIO(HEADER+rows),NOW)
class ReviewTests(unittest.TestCase):
    def test_ranking(self):
        r=parse("R1,IT,2,2,open,\nR2,IT,5,5,open,2026-12-13\n")
        self.assertEqual([(x["risk_id"],x["score"]) for x in r["risks"]],[("R2",25),("R1",4)])
    def test_overdue(self):
        r=parse("R1,IT,2,2,open,2026-12-11\nR2,IT,2,2,in_progress,2026-12-12\n")
        self.assertEqual(r["overdue"],1)
    def test_closed_and_accepted_excluded_from_action_counts(self):
        r=parse("R1,,3,3,closed,2026-12-11\nR2,,3,4,accepted,\n")
        self.assertEqual((r["overdue"],r["missing_owner"],r["missing_due_date"]),(0,0,0))
    def test_missing_active_governance_fields(self):
        r=parse("R1,,3,4,in_progress,\n")
        self.assertEqual((r["missing_owner"],r["missing_due_date"]),(1,1))
    def test_duplicate_casefold(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            parse("R1,IT,1,1,open,\nr1,IT,2,2,closed,\n")
    def test_invalid_rating_or_status(self):
        for row in ("R1,IT,0,5,open,\n","R1,IT,2,5,invalid,\n","R1,IT,1,10,open,\n"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                parse(row)
    def test_bad_date(self):
        with self.assertRaisesRegex(ValueError,"due date"):
            parse("R1,IT,1,1,open,2026-02-30\n")
    def test_headers_and_bad_width(self):
        for csv_text in ("risk_id,status\nA,open\n", HEADER+"A,IT,1,1,open,\nB,IT,2\n",HEADER+"A,IT,1,1,open,,extra\n"):
            with self.subTest(csv_text=csv_text), self.assertRaises(ValueError):
                review(io.StringIO(csv_text),NOW)
    def test_empty_register(self):
        self.assertEqual(parse("")["total"],0)
    def test_real_cli_stderr_attribution_and_stdout(self):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name("risk_review.py")),"example.csv","--as-of","2026-12-12"],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn(CREDIT,p.stderr)
        self.assertEqual(json.loads(p.stdout)["overdue"],1)
    def test_cli_bad_date_nonzero(self):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name("risk_review.py")),"example.csv","--as-of","20261212"],capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertIn(CREDIT,p.stderr)
        self.assertFalse(p.stdout)
if __name__=="__main__":
    unittest.main()
