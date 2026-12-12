import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from restore_verify import check,day,unique,verify_file
ROOT=Path(__file__).resolve().parent
ART=ROOT/"restored-example.txt"
REC=ROOT/"receipt-example.json"
X=json.loads(REC.read_text())
AS_OF=day("2026-12-12")

def review(x=X,p=ART,age=90,retention=30):
    return check(x,p,AS_OF,age,retention,4096)

class Tests(unittest.TestCase):
    def test_valid_proof_file(self):
        r=review()
        self.assertTrue(r["passed"])
        self.assertEqual(r["drill_age_days"],27)

    def test_changed_artifact(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"changed";p.write_bytes(ART.read_bytes()+b"\n")
            self.assertFalse(review(p=p)["checks"]["artifact_sha256_match"])

    def test_inclusive_drill_and_retention(self):
        self.assertTrue(review(age=27,retention=140)["passed"])
        self.assertFalse(review(age=26,retention=141)["passed"])

    def test_isolation_is_independent(self):
        self.assertFalse(review({**X,"isolated_restore":False})["checks"]["isolation_recorded"])

    def test_future_or_reversed_dates(self):
        with self.assertRaisesRegex(ValueError,"inconsistent"):
            review({**X,"restore_test_on":"2027-01-01"})
        with self.assertRaisesRegex(ValueError,"inconsistent"):
            review({**X,"restore_test_on":"2026-01-01"})

    def test_byte_cap(self):
        with self.assertRaisesRegex(ValueError,"byte limit"):
            verify_file(ART,1)

    def test_symlink_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"link"
            try:
                p.symlink_to(ART)
            except (OSError,NotImplementedError) as e:
                self.skipTest(f"symlink unavailable: {e}")
            with self.assertRaisesRegex(ValueError,"non-symlink"):
                verify_file(p,4096)

    def test_duplicate_field_refused(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            json.loads('{"isolation":true,"isolation":false}',object_pairs_hook=unique)

    def test_cli(self):
        cmd=[sys.executable,str(ROOT/"restore_verify.py"),str(REC),str(ART),"--as-of","2026-12-12"]
        ok=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(ok.returncode,0,ok.stderr)
        self.assertIn("Adam Joseph Rivers",ok.stderr)
        stale=subprocess.run([*cmd,"--max-drill-age","1"],capture_output=True,text=True)
        self.assertEqual(stale.returncode,1,stale.stderr)
        bad=subprocess.run([*cmd,"--max-bytes","1"],capture_output=True,text=True)
        self.assertEqual(bad.returncode,2)
        self.assertFalse(bad.stdout)
