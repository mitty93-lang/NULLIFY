# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from boundary_audit import audit,load

ROOT = Path(__file__).resolve().parent


class Audit(unittest.TestCase):
    def setUp(self):
        self.d=load(ROOT/"example-model.json")

    def test_in_scope_policy_satisfied(self):
        self.assertEqual(audit(self.d)["results"][0]["status"],"covered")

    def test_missing_control(self):
        r=audit(self.d)["results"][1]
        self.assertEqual((r["status"],r["missing"]),("gap",["service-identity"]))

    def test_reverse_flow_requires_rule(self):
        self.assertEqual(audit(self.d)["results"][2]["status"],"no_policy")

    def test_same_zone_not_a_crossing(self):
        r=audit(self.d)
        self.assertEqual((r["flows"],r["boundary_crossings"],r["blocked_crossings"]),(4,3,2))

    def test_policy_is_class_specific(self):
        self.d["flows"][2]["class"]="public"
        self.d["flows"][2]["from"]="browser"
        self.assertEqual(audit(self.d)["results"][2]["status"],"no_policy")

    def test_rejects_orphan_or_unrelated_evidence(self):
        for key,value in [("flow","bad"),("flow","f-render"),("control","logging")]:
            want=dict(self.d["evidence"][0])
            self.d["evidence"][0][key]=value
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                audit(self.d)
            self.d["evidence"][0]=want

    def test_rejects_duplicate_rule(self):
        self.d["policies"].append(self.d["policies"][0])
        with self.assertRaisesRegex(ValueError,"duplicate policy"):
            audit(self.d)

    def test_unknown_node_rejected(self):
        self.d["flows"][0]["from"]="inexistent"
        with self.assertRaisesRegex(ValueError,"unknown node"):
            audit(self.d)

    def test_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp,"bad.json");p.write_text('{"zones":[],"zones":[]}')
            with self.assertRaisesRegex(ValueError,"duplicate JSON key"):
                load(p)

    def test_output_independent_of_input_order(self):
        before=audit(self.d)
        for v in self.d.values():
            v.reverse()
        self.assertEqual(audit(self.d),before)

    def test_report_expansion_limit(self):
        with patch("boundary_audit.MAX_BINDINGS",3), self.assertRaisesRegex(ValueError,"bindings"):
            audit(self.d)

    def test_cli_exit_and_credit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp,"model.json")
            cmd=[sys.executable,str(ROOT/"boundary_audit.py"),str(p)]
            documents=[(self.d,1),({**self.d,"flows":self.d["flows"][:1],
                                    "evidence":self.d["evidence"][:2]},0),({},2)]
            for d,n in documents:
                p.write_text(json.dumps(d))
                r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,n,r.stderr)
                self.assertIn("Adam Joseph Rivers",r.stderr)
                self.assertEqual(bool(r.stdout),n!=2)
