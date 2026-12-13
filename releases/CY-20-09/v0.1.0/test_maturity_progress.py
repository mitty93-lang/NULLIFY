# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import copy
import csv
import json
from pathlib import Path
import subprocess
import sys
import unittest
import maturity_progress as m

ROOT=Path(__file__).parent
EX=ROOT/"example-snapshots.json"


class Tests(unittest.TestCase):
    def setUp(self):self.d,self.digest=m.read(EX)

    def period(self):return m.compare(self.d)["periods"][0]

    def test_categories_and_denominator(self):
        r=self.period()
        self.assertEqual(r["counts"],dict(improved=1,declined=1,unchanged=1,not_comparable=1,added_to_scope=1,removed_from_scope=1))
        self.assertEqual((r["comparable_controls"],r["shared_scope"]),(3,4))
        self.assertEqual(r["improvement_share"],{"numerator":1,"denominator":3})

    def test_matrix_orientation(self):
        a=self.period()["transition_matrix"]
        self.assertEqual((a[2][3],a[3][2],a[2][2]),(1,1,1))
        self.assertEqual(sum(map(sum,a)),3)

    def test_zero_is_rated(self):
        x=next(r for r in self.period()["changes"] if r["control_id"]=="Email")
        self.assertEqual((x["from_level"],x["state"]),(0,"removed_from_scope"))

    def test_missing_is_not_decline(self):
        x=next(r for r in self.period()["changes"] if r["control_id"]=="Logging")
        self.assertEqual((x["to_level"],x["state"]),(None,"not_comparable"))

    def test_comparable_count_empty(self):
        self.d["snapshots"][0]["controls"]=[]
        self.assertIsNone(self.period()["improvement_share"])

    def test_sorted_and_repeatable(self):
        r=self.period();self.d["snapshots"].reverse()
        for x in self.d["snapshots"]:x["controls"].reverse()
        self.assertEqual(r,self.period())

    def test_duplicate_date(self):
        self.d["snapshots"].append(copy.deepcopy(self.d["snapshots"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate snapshot"):self.period()

    def test_bad_maturity_values(self):
        for bad in (True,5,-1):
            self.d["snapshots"][0]["controls"][0]["level"]=bad
            with self.assertRaises(ValueError):self.period()

    def test_evidence_is_required(self):
        self.d["snapshots"][0]["controls"][0]["evidence"]=None
        with self.assertRaisesRegex(ValueError,"opaque"):self.period()

    def test_formula_like_id_rejected(self):
        self.d["snapshots"][0]["controls"][0]["id"]="=ABC()"
        with self.assertRaisesRegex(ValueError,"opaque"):self.period()

    def test_cli_both_formats(self):
        cmd=[sys.executable,str(ROOT/"maturity_progress.py"),str(EX)]
        r=subprocess.run(cmd,capture_output=True,check=True)
        self.assertIn(b"Adam Joseph Rivers",r.stderr)
        self.assertEqual(json.loads(r.stdout)["input_sha256"],self.digest)
        res=subprocess.check_output(cmd+["--format","csv"],text=True)
        self.assertEqual(len(list(csv.DictReader(res.splitlines()))),6)
