import json
from pathlib import Path
import subprocess
import sys
import unittest
from obligations import calendar,day,fold,review,unique

ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/"example-obligations.json").read_text())
DATE=day("2026-12-12")

class Tests(unittest.TestCase):
    def test_escalations(self):
        r=review(DATA,DATE,30)
        self.assertEqual(r["escalation_ids"],["P-001","P-002","P-003"])
        self.assertEqual(r["counts"],{"overdue":1,"due_today":1,"later":1,"closed":1})

    def test_closed_requires_receipt(self):
        with self.assertRaisesRegex(ValueError,"requires a receipt"):
            review([{**DATA[3],"receipt":None}],DATE,30)

    def test_finite_windows(self):
        d=[{**DATA[0],"due":"2026-12-13"}]
        self.assertEqual(review(d,DATE,0)["escalation_ids"],[])
        self.assertEqual(review(d,DATE,1)["escalation_ids"],["P-001"])

    def test_ics_escapes_and_omits_closed(self):
        x=calendar(review(DATA,DATE,30),"fictional")
        self.assertEqual(x.count(b"BEGIN:VEVENT"),3)
        self.assertIn(b"SUMMARY:Review data inventory\\, then approve\r\n",x)
        self.assertIn(b"SUMMARY:Supplier review\\; evidence pending\r\n",x)
        self.assertNotIn(b"review-001",x)
        self.assertNotIn(b"programme report",x)
        self.assertIn(b"DTSTART;VALUE=DATE:20261212\r\n",x)

    def test_utf8_fold_preserves_text(self):
        long="SUMMARY:"+"é界"*65
        line=fold(long)
        self.assertTrue(all(len(p)<=75 for p in line.split(b"\r\n")))
        self.assertEqual(line.replace(b"\r\n ",b"").decode(),long)

    def test_stable_uid_between_reviews(self):
        def ids(report,ns):
            b=calendar(report,ns).replace(b"\r\n ",b"")
            return [x for x in b.split(b"\r\n") if x.startswith(b"UID:")]
        a,b=review(DATA,DATE,30),review(DATA,day("2026-12-13"),30)
        self.assertEqual(ids(a,"fictional"),ids(b,"fictional"))
        self.assertNotEqual(ids(a,"local"),ids(a,"fictional"))

    def test_duplicate_field_and_ids(self):
        with self.assertRaisesRegex(ValueError,"duplicate JSON"):
            json.loads('{"id":"x","id":"y"}',object_pairs_hook=unique)
        with self.assertRaisesRegex(ValueError,"duplicate or invalid"):
            review(DATA+DATA,DATE,2)

    def test_cli_formats(self):
        cmd=[sys.executable,str(ROOT/"obligations.py"),str(ROOT/"example-obligations.json"),"--as-of","2026-12-12"]
        a=subprocess.run(cmd,capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(a.stdout),review(DATA,DATE,30))
        self.assertIn("Adam Joseph Rivers",a.stderr)
        b=subprocess.run([*cmd,"--format","ics"],capture_output=True,check=True)
        self.assertEqual(b.stdout,calendar(review(DATA,DATE,30),"local"))
        bad=subprocess.run([*cmd,"--window","400"],capture_output=True)
        self.assertEqual(bad.returncode,2)
