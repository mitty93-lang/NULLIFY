# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from workload_inventory import CREDIT, inventory, read

ROOT=Path(__file__).resolve().parent
FILES=("pods.json","accounts.json","policy.json")

class TestInventory(unittest.TestCase):
    def setUp(self):
        self.p,self.a,self.b=[json.loads((ROOT/f).read_text()) for f in FILES]

    def rows(self):
        return {r["pod"]:r for r in inventory(self.p,self.a,self.b)["pods"]}

    def test_sample(self):
        self.assertEqual(inventory(self.p,self.a,self.b)["counts"],
                         {"pods":4,"review":2,"accounts":2,"projected_token_sources":2})

    def test_override_and_account_default(self):
        r=self.rows()
        self.assertEqual((r["gateway"]["automount_configured"],r["gateway"]["automount_source"]),(False,"pod"))
        self.assertEqual((r["cleanup"]["automount_configured"],r["cleanup"]["automount_source"]),(False,"service_account"))
        self.assertEqual((r["report"]["automount_configured"],r["report"]["automount_source"]),(True,"kubernetes_default"))

    def test_projection_is_independent(self):
        self.assertEqual(self.rows()["gateway"]["projections"][0]["audience_status"],"allowed")
        self.assertIn("projected_audience_not_allowed",self.rows()["report"]["issues"])

    def test_standard_mount_shape_and_implicit(self):
        v=self.p["items"][1]["spec"]["volumes"][0]
        token=v["projected"]["sources"][0]["serviceAccountToken"]
        token.pop("audience")
        self.assertIn("projected_audience_not_declared",self.rows()["report"]["issues"])
        v["name"]="kube-api-access-borrowed"
        v["projected"]["sources"].extend([{"configMap":{"name":"kube-root-ca.crt"}},{"downwardAPI":{}}])
        self.assertNotIn("projected_audience_not_declared",self.rows()["report"]["issues"])

    def test_missing_account(self):
        r=self.rows()["broken"]
        self.assertIsNone(r["automount_configured"])
        self.assertIn("service_account_not_in_export",r["issues"])

    def test_invalid_pagination(self):
        self.p["metadata"]={"continue":"next-page"}
        with self.assertRaisesRegex(ValueError,"paginated"):
            self.rows()

    def test_duplicate_bindings(self):
        self.b["bindings"]*=2
        with self.assertRaisesRegex(ValueError,"duplicate binding"):
            self.rows()

    def test_bad_boolean(self):
        self.p["items"][0]["spec"]["automountServiceAccountToken"]="false"
        with self.assertRaisesRegex(ValueError,"Boolean"):
            self.rows()

    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            q=Path(tmp)/"bad.json";q.write_text('{"kind":"PodList","kind":"List"}')
            with self.assertRaisesRegex(ValueError,"duplicate JSON"):
                read(q)

    def test_cli_format_and_gate(self):
        cmd=[sys.executable,str(ROOT/"workload_inventory.py"),*(str(ROOT/x) for x in FILES)]
        p=subprocess.run(cmd+["--require-clear"],capture_output=True,text=True)
        self.assertEqual(p.returncode,3);self.assertIn(CREDIT,p.stderr)
        self.assertEqual(json.loads(p.stdout)["input_sha256"]["pods"],hashlib.sha256((ROOT/FILES[0]).read_bytes()).hexdigest())
        q=subprocess.check_output(cmd+["--format","csv"],text=True)
        self.assertEqual([r["pod"] for r in csv.DictReader(io.StringIO(q))],["broken","report"])

    def test_ten_thousand_pods(self):
        self.p["items"].extend({"metadata":{"name":f"batch-{i}","namespace":"payments"},"spec":{"serviceAccountName":"gateway"}} for i in range(10000))
        r=inventory(self.p,self.a,self.b)["counts"]
        self.assertEqual((r["pods"],r["review"]),(10004,2))
