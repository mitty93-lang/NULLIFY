# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import allowlist_compile as tool

ROOT=Path(__file__).parent
A=ROOT/"example-approvals.json"; I=ROOT/"example-inventory.json"

class Tests(unittest.TestCase):
    def setUp(self):self.a,_=tool.read(A); self.i,_=tool.read(I)

    def build(self,day="2026-12-13"):return tool.compile_rules(self.a,self.i,day)

    def test_compiled_rule(self):
        r=self.build()
        self.assertEqual(len(r["rules"]),1)
        self.assertEqual(r["rules"][0]["approval_id"],"APR-1")
        self.assertEqual(r["unobserved_approval_ids"],["APR-3"])

    def test_new_versions_and_expiration(self):
        r=self.build()
        self.assertEqual({x["reason"] for x in r["review"]},{"approval_expired","unapproved_digest_or_scope"})

    def test_inclusive_valid_through(self):
        self.assertEqual(len(self.build("2026-12-01")["rules"]),2)

    def test_future_start(self):
        self.assertIn("approval_not_yet_valid",{x["reason"] for x in self.build("2026-10-12")["review"]})

    def test_scope_and_owner_bound(self):
        for field in ("scope","owner"):
            original=copy.deepcopy(self.i)
            self.i["records"][0][field]="another"
            self.assertFalse(self.build()["rules"])
            self.i=original

    def test_conflicting_observed_digests(self):
        row={**self.i["records"][0],"observation_id":"OBS-X","sha256":"f"*64}
        self.i["records"].append(row)
        out=self.build()
        self.assertFalse(out["rules"])
        self.assertEqual(sum(r["reason"]=="multiple_observed_digests" for r in out["review"]),2)

    def test_exact_digest_normalizes_case(self):
        self.i["records"][0]["sha256"]=self.i["records"][0]["sha256"].upper()
        self.assertEqual(len(self.build()["rules"]),1)

    def test_deterministic_sort(self):
        before=self.build(); self.i["records"].reverse(); self.a["records"].reverse()
        self.assertEqual(json.dumps(before),json.dumps(self.build()))

    def test_duplicate_approvals(self):
        self.a["records"].append({**self.a["records"][0],"approval_id":"APR-X"})
        with self.assertRaisesRegex(ValueError,"duplicate"):self.build()

    def test_reject_wildcard_digest(self):
        self.i["records"][0]["sha256"]="*"
        with self.assertRaisesRegex(ValueError,"digest"):self.build()

    def test_cli_hashes_and_failure(self):
        cmd=[sys.executable,str(ROOT/"allowlist_compile.py"),str(A),str(I),"--as-of"]
        r=subprocess.run(cmd+["2026-12-13"],capture_output=True,check=True)
        self.assertIn(b"Adam Joseph Rivers",r.stderr)
        self.assertEqual(json.loads(r.stdout)["input_sha256"],{"approvals":tool.read(A)[1],"inventory":tool.read(I)[1]})
        r=subprocess.run(cmd+["not-a-date"],capture_output=True)
        self.assertEqual((r.returncode,r.stdout),(2,b""))
