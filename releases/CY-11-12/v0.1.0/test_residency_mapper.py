# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from residency_mapper import CREDIT, map_routes, parse_input

ROOT = Path(__file__).resolve().parent


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.p=json.loads((ROOT/"policy.json").read_text())
        self.i=json.loads((ROOT/"inventory.json").read_text())

    def run_report(self):
        return map_routes(self.p,self.i)

    def test_reference_workflow(self):
        r=self.run_report()
        self.assertEqual(r["summary"],dict(datasets=2,review_rows=3,catalogue_routes=5))
        self.assertEqual([x["reason"] for x in r["review"]],
                         ["outside_allowed_locations","location_unknown","unreachable_route_source"])
        self.assertEqual(r["review"][0]["route_ids"],["r1","r2"])
        self.assertEqual(r["datasets"][1]["review_count"],0)

    def test_shortest_of_two_origins(self):
        self.i["datasets"][0]["origins"].append("warehouse")
        r=self.run_report()["review"][0]
        self.assertEqual((r["source_origin"],r["route_ids"]),("warehouse",["r2"]))

    def test_permuted_cycle_is_stable(self):
        self.i["routes"].append(dict(id="c",dataset="orders",source="warehouse",destination="source",operation="transfer"))
        r=self.run_report()
        for k in self.i:
            self.i[k].reverse()
        self.assertEqual(self.run_report(),r)

    def test_unknown_origin(self):
        self.i["nodes"][0]["location"]=None
        r=next(r for r in self.run_report()["review"] if r["node"]=="source")
        self.assertEqual(r["route_ids"],[])
        self.assertEqual(r["reason"],"location_unknown")

    def test_duplicate_lane(self):
        self.i["routes"].append({**self.i["routes"][0],"id":"fresh"})
        with self.assertRaisesRegex(ValueError,"duplicate route"):
            self.run_report()

    def test_invalid_metadata(self):
        self.i["routes"][0]["operation"]="delete"
        with self.assertRaisesRegex(ValueError,"unknown"):
            self.run_report()

    def test_invalid_source_node(self):
        self.i["routes"][0]["source"]="missing"
        with self.assertRaisesRegex(ValueError,"unknown"):
            self.run_report()

    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as path:
            p=Path(path)/"q.json";p.write_text('{"routes":[],"routes":[]}')
            with self.assertRaisesRegex(ValueError,"duplicate JSON"):
                parse_input(p)

    def test_no_rule_fails(self):
        self.p["location_rules"].pop(0)
        with self.assertRaisesRegex(ValueError,"class rule"):
            self.run_report()

    def test_cli(self):
        cmd=[sys.executable,str(ROOT/"residency_mapper.py"),str(ROOT/"policy.json"),str(ROOT/"inventory.json")]
        r=subprocess.run(cmd+["--require-clear"],capture_output=True,text=True)
        self.assertEqual(r.returncode,3)
        self.assertIn(CREDIT,r.stderr)
        self.assertEqual(len(json.loads(r.stdout)["input_sha256"]["policy"]),64)
        r=subprocess.check_output(cmd+["--format","csv"],text=True)
        rows=list(csv.DictReader(io.StringIO(r)))
        self.assertEqual(rows[0]["route_ids"],"r1;r2")

    def test_ten_thousand_routes(self):
        self.i["nodes"].extend({"id":f"n{i}","location":"DE"} for i in range(10000))
        self.i["routes"].extend(dict(id=f"bulk{i}",dataset="orders",source="source",
                                     destination=f"n{i}",operation="replica") for i in range(10000))
        report=self.run_report()
        self.assertEqual(report["datasets"][0]["reached_nodes"],10004)
        self.assertEqual(report["summary"]["review_rows"],3)
