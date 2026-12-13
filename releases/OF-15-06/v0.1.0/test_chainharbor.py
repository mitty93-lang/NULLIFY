# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
from copy import deepcopy
from datetime import datetime,timedelta
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from chainharbor import CREDIT,plan

ROOT=Path(__file__).resolve().parent
ASOF="2026-12-12T06:00:00Z"
FILES=("catalogue-example.json","policy-example.json")

class PlanTests(unittest.TestCase):
    def setUp(self):
        self.cat,self.pol=(json.loads((ROOT/f).read_text()) for f in FILES)

    def rows(self,t=ASOF):
        return {r["workload"]:r for r in plan(self.cat,self.pol,t)["workloads"]}

    def test_demo_chain(self):
        orders=self.rows()["orders"]
        self.assertEqual([i["backup"] for i in orders["restore_steps"]],["orders-full","orders-diff","orders-inc"])
        self.assertEqual(orders["age_seconds"],3600)
        self.assertEqual(orders["blocked_candidates"][0]["reason"],"parent_not_in_export")
        self.assertEqual(orders["status"],"within_goal")

    def test_missed_age_and_quarantine(self):
        r=self.rows()
        self.assertEqual(r["billing"]["status"],"older_than_goal")
        self.assertEqual(r["warehouse"]["status"],"unrecoverable")
        self.assertEqual(r["warehouse"]["blocked_candidates"][0]["first_failed_dependency"],"warehouse-full")

    def test_cutoff_excludes_future(self):
        r=self.rows("2026-12-12T04:00:00Z")
        self.assertEqual(r["orders"]["selected"],"orders-diff")
        self.assertEqual(r["orders"]["eligible_catalogue_rows"],2)

    def test_cross_workload_parent(self):
        self.cat["backups"][3]["parent"]="billing-full"
        self.assertEqual(self.rows()["orders"]["blocked_candidates"][0]["reason"],"parent_workload_mismatch")

    def test_temporal_dependency(self):
        self.cat["backups"][2]["parent"]="orders-last"
        reasons={r["reason"] for r in self.rows()["orders"]["blocked_candidates"]}
        self.assertIn("parent_not_earlier",reasons)

    def test_invalid_differential_parent(self):
        self.cat["backups"][3].update(parent="orders-inc",kind="differential")
        self.assertEqual(self.rows()["orders"]["blocked_candidates"][0]["reason"],"differential_parent_not_full")

    def test_shortest_then_lexical(self):
        t="2026-12-12T05:00:00Z"
        for k in ("z-full","a-full"):
            self.cat["backups"].append(dict(id=k,workload="orders",kind="full",parent=None,
                                            recovery_point=t,status="available"))
        self.assertEqual(self.rows()["orders"]["selected"],"a-full")

    def test_duplicate_id(self):
        self.cat["backups"].append(deepcopy(self.cat["backups"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.rows()

    def test_boolean_policy_rejected(self):
        self.pol["workloads"][0]["max_age_seconds"]=True
        with self.assertRaisesRegex(ValueError,"invalid"):
            self.rows()

    def test_ten_thousand_step_iterative(self):
        base=datetime.fromisoformat("2026-12-12T00:00:00")
        self.cat={"backups":[dict(id=f"b{i}",workload="orders",kind="incremental" if i else "full",
                                  parent=f"b{i-1}" if i else None,
                                  recovery_point=(base+timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                  status="available") for i in range(10001)]}
        r=self.rows()["orders"]
        self.assertEqual((r["selected"],len(r["restore_steps"])),("b9999",10000))
        self.assertEqual(r["blocked_candidates"][0]["reason"],"chain_too_long")

    def test_packaged_cli_and_digest(self):
        args=[sys.executable,str(ROOT/"chainharbor.py"),*(str(ROOT/f) for f in FILES),"--as-of",ASOF]
        p=subprocess.run(args+["--require-goals"],capture_output=True,text=True)
        self.assertEqual(p.returncode,3)
        self.assertIn(CREDIT,p.stderr)
        result=json.loads(p.stdout)
        self.assertEqual(result["input_sha256"]["catalogue"],hashlib.sha256((ROOT/FILES[0]).read_bytes()).hexdigest())
        self.assertEqual(result,json.loads((ROOT/"example-report.json").read_text()))
