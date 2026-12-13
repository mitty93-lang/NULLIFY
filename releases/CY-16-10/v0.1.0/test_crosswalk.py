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
from crosswalk_delta import CREDIT,compare,read

ROOT=Path(__file__).resolve().parent
FILES=("before-example.json","after-example.json")

class CompareTests(unittest.TestCase):
    def setUp(self):
        self.a,self.b=[json.loads((ROOT/k).read_text()) for k in FILES]

    def report(self):
        return compare(self.a,self.b)

    def test_role_drop_and_new_requirement(self):
        r=self.report()
        self.assertEqual(r["current_coverage"],{"direct":1,"supporting_only":2,"unmapped":0})
        self.assertEqual([i["requirement"] for i in r["coverage_changes"] if i["review"]],["REQ-2","REQ-4"])

    def test_added_removed_and_retitle(self):
        r=self.report()
        self.assertEqual(r["requirements"]["removed"],["REQ-3"])
        self.assertEqual(r["controls"]["added"],["CTL-SBOM"])
        self.assertEqual(r["controls"]["retitled"],["CTL-1"])

    def test_evidence_only_mapping_change_retained(self):
        r=self.report()
        entry=next(x for x in r["links"] if x["control"]=="CTL-1")
        self.assertEqual((entry["before"]["evidence_ref"],entry["after"]["evidence_ref"]),("MAP-17","MAP-22"))
        self.assertEqual(r["requirements_by_changed_control"]["CTL-1"],["REQ-1"])

    def test_revision_required(self):
        self.b["revision"]=self.a["revision"]
        with self.assertRaisesRegex(ValueError,"distinct revisions"):
            self.report()

    def test_same_framework_required(self):
        self.b["framework"]="other"
        with self.assertRaisesRegex(ValueError,"one declared framework"):
            self.report()

    def test_dangling_mapping(self):
        self.b["controls"].pop()
        with self.assertRaisesRegex(ValueError,"unknown mapping endpoint"):
            self.report()

    def test_duplicate_pair(self):
        self.b["links"]*=2
        with self.assertRaisesRegex(ValueError,"duplicate mapping"):
            self.report()

    def test_stable_output_by_input_order(self):
        expected=self.report()
        for f in ("requirements","controls","links"):
            self.a[f].reverse();self.b[f].reverse()
        self.assertEqual(self.report(),expected)

    def test_unchanged_unmapped_is_not_new_review(self):
        a={"id":"REQ-X","title":"Existing unmapped item"}
        self.a["requirements"].append(a);self.b["requirements"].append(a)
        r=self.report()
        self.assertEqual(r["current_coverage"]["unmapped"],1)
        self.assertEqual(r["new_review_items"],2)

    def test_10000_additions(self):
        for j in range(10000):
            key=f"bulk-{j}"
            self.b["requirements"].append({"id":key,"title":"Added requirement"})
            self.b["links"].append({"requirement":key,"control":"CTL-1","relation":"direct","evidence_ref":"MAP-BULK"})
        r=self.report()
        self.assertEqual(r["current_coverage"]["direct"],10001)
        self.assertEqual(r["new_review_items"],2)

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            x=Path(d)/"dup"; x.write_text('{"schema":"x","schema":"y"}')
            with self.assertRaisesRegex(ValueError,"duplicate JSON"):
                read(x)

    def test_cli_json_and_csv(self):
        cmd=[sys.executable,str(ROOT/"crosswalk_delta.py"),*(str(ROOT/f) for f in FILES)]
        x=subprocess.run(cmd+["--require-no-regression"],capture_output=True,text=True)
        self.assertEqual(x.returncode,3);self.assertIn(CREDIT,x.stderr)
        report=json.loads(x.stdout)
        self.assertEqual(report["input_sha256"]["before"],hashlib.sha256((ROOT/FILES[0]).read_bytes()).hexdigest())
        y=subprocess.check_output(cmd+["--format","csv"],text=True)
        self.assertEqual([i["requirement"] for i in csv.DictReader(io.StringIO(y)) if i["review"]=="true"],["REQ-2","REQ-4"])
