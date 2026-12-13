# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from patchqueue import CREDIT,queue

ROOT=Path(__file__).resolve().parent
FIXTURE="{\n  \"kev\": {\n    \"catalogVersion\": \"2026.12.01\",\n    \"dateReleased\": \"2026-12-01T12:00:00.000Z\",\n    \"count\": 2,\n    \"vulnerabilities\": [\n      {\n        \"cveID\": \"CVE-2021-44228\",\n        \"dateAdded\": \"2021-12-10\",\n        \"dueDate\": \"2021-12-24\"\n      },\n      {\n        \"cveID\": \"CVE-2014-0160\",\n        \"dateAdded\": \"2022-02-10\",\n        \"dueDate\": \"2022-08-10\"\n      }\n    ]\n  },\n  \"inventory\": {\n    \"findings\": [\n      {\n        \"id\": \"F-1\",\n        \"asset\": \"sample-app\",\n        \"cve\": \"CVE-2021-44228\",\n        \"owner\": \"platform\",\n        \"criticality\": \"critical\",\n        \"exposure\": \"internet\",\n        \"state\": \"open\",\n        \"local_target\": \"2026-12-12\",\n        \"evidence_ref\": null\n      },\n      {\n        \"id\": \"F-2\",\n        \"asset\": \"sample-internal\",\n        \"cve\": \"CVE-2014-0160\",\n        \"owner\": \"network\",\n        \"criticality\": \"high\",\n        \"exposure\": \"internal\",\n        \"state\": \"open\",\n        \"local_target\": \"2026-12-15\",\n        \"evidence_ref\": null\n      },\n      {\n        \"id\": \"F-3\",\n        \"asset\": \"sample-other\",\n        \"cve\": \"CVE-2020-0000\",\n        \"owner\": null,\n        \"criticality\": \"normal\",\n        \"exposure\": \"unknown\",\n        \"state\": \"open\",\n        \"local_target\": null,\n        \"evidence_ref\": null\n      },\n      {\n        \"id\": \"F-4\",\n        \"asset\": \"sample-completed\",\n        \"cve\": \"CVE-2014-0160\",\n        \"owner\": \"network\",\n        \"criticality\": \"normal\",\n        \"exposure\": \"internal\",\n        \"state\": \"remediated\",\n        \"local_target\": \"2026-12-01\",\n        \"evidence_ref\": \"CHANGE-314\"\n      }\n    ]\n  }\n}\n"
ASOF="2026-12-13"

class PatchTests(unittest.TestCase):
    def setUp(self):
        c=json.loads(FIXTURE)
        self.k,self.i=c["kev"],c["inventory"]

    def report(self):
        return queue(self.k,self.i,ASOF)

    def test_sample_order(self):
        x=self.report()
        self.assertEqual([r["id"] for r in x["queue"]],["F-1","F-2","F-3"])
        self.assertEqual(x["summary"]["open_kev"],2)

    def test_cisa_due_separate(self):
        row=self.report()["queue"][0]
        self.assertEqual((row["kev_display_due"],row["local_target"]),("2021-12-24","2026-12-12"))

    def test_remediated_filtered(self):
        self.assertEqual(self.report()["summary"]["remediated"],1)
        self.i["findings"][3]["evidence_ref"]=None
        with self.assertRaisesRegex(ValueError,"evidence reference"):
            self.report()

    def test_due_on_cutoff_not_overdue(self):
        self.i["findings"][0]["local_target"]=ASOF
        self.assertEqual(self.report()["summary"]["local_overdue"],0)

    def test_snapshot_postdates_cutoff(self):
        self.k["dateReleased"]="2026-12-15T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"postdates"):
            self.report()

    def test_kev_count_validation(self):
        self.k["count"]=100
        with self.assertRaisesRegex(ValueError,"count"):
            self.report()

    def test_duplicate_asset_cve(self):
        r=deepcopy(self.i["findings"][0]);r["id"]="fresh"
        self.i["findings"].append(r)
        with self.assertRaisesRegex(ValueError,"duplicate finding"):
            self.report()

    def test_no_cisa_description_leak(self):
        self.k["vulnerabilities"][0]["shortDescription"]="extra"
        self.assertNotIn("extra",json.dumps(self.report()))

    def test_scale_10000_assets(self):
        r=self.i["findings"][0]
        self.i["findings"].extend({**r,"id":f"scale-{j}","asset":f"host-{j}"} for j in range(10000))
        self.assertEqual(self.report()["summary"]["open_kev"],10002)

    def test_permutation_stable(self):
        r=self.report();self.i["findings"].reverse();self.k["vulnerabilities"].reverse()
        self.assertEqual(self.report(),r)

    def launch(self,*extra,data=FIXTURE):
        return subprocess.run([sys.executable,str(ROOT/"patchqueue.py"),"--stdin","--as-of",ASOF,*extra],
                              input=data,text=True,capture_output=True)

    def test_actual_cli_json_owner_gate(self):
        p=self.launch("--require-owned")
        self.assertEqual(p.returncode,3)
        self.assertIn(CREDIT,p.stderr)
        self.assertEqual(json.loads(p.stdout)["summary"]["missing_owner"],1)

    def test_actual_cli_csv(self):
        p=self.launch("--format","csv")
        self.assertEqual(p.returncode,0)
        self.assertIn("F-1,sample-app,CVE-2021-44228",p.stdout)
        self.assertNotIn("F-4",p.stdout)

    def test_actual_cli_rejects_invalid(self):
        p=self.launch(data='{"kev":{},"inventory":{}}')
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,"")
