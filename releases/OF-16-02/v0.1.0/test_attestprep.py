# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
from copy import deepcopy
from datetime import date,timedelta
import json
from pathlib import Path
import subprocess
import sys
import unittest
from attestprep import CREDIT,run

ROOT=Path(__file__).resolve().parent
FIXTURE="{\n  \"plan\": {\n    \"requirements\": [\n      {\n        \"control\": \"ACCESS\",\n        \"kind\": \"review\",\n        \"owner\": \"identity-team\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-30\",\n        \"due_on\": \"2026-12-10\",\n        \"max_review_age_days\": 45\n      },\n      {\n        \"control\": \"RECOVERY\",\n        \"kind\": \"exercise\",\n        \"owner\": \"operations\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-30\",\n        \"due_on\": \"2026-12-12\",\n        \"max_review_age_days\": 20\n      },\n      {\n        \"control\": \"CHANGE\",\n        \"kind\": \"approval\",\n        \"owner\": \"release-team\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-30\",\n        \"due_on\": \"2026-12-15\",\n        \"max_review_age_days\": 45\n      }\n    ]\n  },\n  \"evidence_register\": {\n    \"evidence\": [\n      {\n        \"id\": \"A1\",\n        \"control\": \"ACCESS\",\n        \"kind\": \"review\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-15\",\n        \"status\": \"accepted\",\n        \"reviewed_on\": \"2026-11-16\",\n        \"sha256\": \"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\"\n      },\n      {\n        \"id\": \"A2\",\n        \"control\": \"ACCESS\",\n        \"kind\": \"review\",\n        \"window_start\": \"2026-11-16\",\n        \"window_end\": \"2026-11-30\",\n        \"status\": \"accepted\",\n        \"reviewed_on\": \"2026-12-01\",\n        \"sha256\": \"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\"\n      },\n      {\n        \"id\": \"R1\",\n        \"control\": \"RECOVERY\",\n        \"kind\": \"exercise\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-15\",\n        \"status\": \"accepted\",\n        \"reviewed_on\": \"2026-11-18\",\n        \"sha256\": \"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc\"\n      },\n      {\n        \"id\": \"R2\",\n        \"control\": \"RECOVERY\",\n        \"kind\": \"exercise\",\n        \"window_start\": \"2026-11-16\",\n        \"window_end\": \"2026-11-30\",\n        \"status\": \"pending\",\n        \"reviewed_on\": null,\n        \"sha256\": \"dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd\"\n      },\n      {\n        \"id\": \"C1\",\n        \"control\": \"CHANGE\",\n        \"kind\": \"approval\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-20\",\n        \"status\": \"accepted\",\n        \"reviewed_on\": \"2026-11-21\",\n        \"sha256\": \"eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee\"\n      },\n      {\n        \"id\": \"C2\",\n        \"control\": \"CHANGE\",\n        \"kind\": \"approval\",\n        \"window_start\": \"2026-11-25\",\n        \"window_end\": \"2026-11-30\",\n        \"status\": \"rejected\",\n        \"reviewed_on\": \"2026-12-01\",\n        \"sha256\": \"ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff\"\n      },\n      {\n        \"id\": \"Z1\",\n        \"control\": \"UNRELATED\",\n        \"kind\": \"exercise\",\n        \"window_start\": \"2026-11-01\",\n        \"window_end\": \"2026-11-30\",\n        \"status\": \"accepted\",\n        \"reviewed_on\": \"2026-12-01\",\n        \"sha256\": \"0000000000000000000000000000000000000000000000000000000000000000\"\n      }\n    ]\n  }\n}\n"
ASOF="2026-12-13"

class Checks(unittest.TestCase):
    def setUp(self):
        raw=json.loads(FIXTURE)
        self.p=raw["plan"];self.e=raw["evidence_register"]

    def report(self):
        return run(self.p,self.e,ASOF)

    def control(self,k):
        return next(r for r in self.report()["requirements"] if r["control"]==k)

    def test_sample(self):
        self.assertEqual(self.report()["summary"],{"requirements":3,"covered":1,"evidence_gap":2,"overdue":1,"unmatched_register_rows":1})

    def test_adjacent_inclusive_intervals(self):
        r=self.control("ACCESS")
        self.assertEqual(r["accepted_register_ids"],["A1","A2"])
        self.assertEqual(r["uncovered_date_intervals"],[])

    def test_partial_date_gap(self):
        r=self.control("CHANGE")
        self.assertEqual(r["uncovered_date_intervals"],[["2026-11-21","2026-11-30"]])
        self.assertEqual(r["excluded_rows"]["rejected"],1)

    def test_stale_and_pending(self):
        r=self.control("RECOVERY")
        self.assertTrue(r["overdue"])
        self.assertEqual(r["excluded_rows"]["stale_review"],1)
        self.assertEqual(r["excluded_rows"]["pending"],1)

    def test_duplicate_register_id(self):
        self.e["evidence"].append(deepcopy(self.e["evidence"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate evidence"):
            self.report()

    def test_future_review_rejected(self):
        self.e["evidence"][0]["reviewed_on"]="2026-12-14"
        with self.assertRaisesRegex(ValueError,"review date"):
            self.report()

    def test_wrong_kind_not_counted(self):
        self.e["evidence"][0]["kind"]="different"
        self.assertEqual(self.control("ACCESS")["uncovered_date_intervals"],[["2026-11-01","2026-11-15"]])

    def test_overlap_does_not_double_count(self):
        self.e["evidence"][1]["window_start"]="2026-11-10"
        duplicate=deepcopy(self.e["evidence"][0]);duplicate["id"]="A3";self.e["evidence"].append(duplicate)
        self.assertEqual(self.control("ACCESS")["uncovered_date_intervals"],[])

    def test_due_boundary(self):
        self.p["requirements"][1]["due_on"]=ASOF
        self.assertFalse(self.control("RECOVERY")["overdue"])

    def test_digest_shape(self):
        self.e["evidence"][0]["sha256"]="unverified"
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            self.report()

    def test_ten_thousand_register_rows(self):
        original=self.e["evidence"][0]
        self.e["evidence"].extend({**original,"id":f"load-{n}"} for n in range(10000))
        self.assertEqual(self.report()["summary"]["covered"],1)

    def launch(self,*extra,data=FIXTURE):
        return subprocess.run([sys.executable,str(ROOT/"attestprep.py"),"--stdin","--as-of",ASOF,*extra],
                              input=data,text=True,capture_output=True)

    def test_actual_cli_json_and_gate(self):
        r=self.launch("--require-complete")
        self.assertEqual(r.returncode,3)
        self.assertIn(CREDIT,r.stderr)
        self.assertEqual(json.loads(r.stdout)["summary"]["evidence_gap"],2)

    def test_actual_cli_csv_and_invalid_input(self):
        r=self.launch("--format","csv")
        self.assertEqual(r.returncode,0)
        self.assertIn("operations,RECOVERY,exercise",r.stdout)
        self.assertLess(r.stdout.index("operations"),r.stdout.index("release-team"))
        self.assertEqual(self.launch(data="{}").returncode,2)
