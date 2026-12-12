# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from segmentation import compare,load,normalized,subtract

ROOT=Path(__file__).resolve().parent


def row(lo,hi,src="frontend",dst="backend",proto="tcp"):
    return dict(source=src,destination=dst,protocol=proto,ports=[lo,hi])


def doc(*rows):
    return dict(schema="nullify.zone-permissions.v1",effective_allows=list(rows))


class Tests(unittest.TestCase):
    def test_equivalent_ranges_and_duplicates(self):
        self.assertTrue(compare(doc(row(1,3),row(4,4),row(2,3)),doc(row(1,4)))["matches"])

    def test_two_sided_difference(self):
        r=compare(doc(row(5,10)),doc(row(8,12)))
        self.assertEqual(r["unexpected_permissions"],[row(11,12)])
        self.assertEqual(r["missing_permissions"],[row(5,7)])

    def test_direction_and_protocol(self):
        r=compare(doc(row(5,5)),doc(row(5,5,"backend","frontend"),row(5,5,proto="udp")))
        self.assertEqual(len(r["missing_permissions"]),1)
        self.assertEqual(len(r["unexpected_permissions"]),2)

    def test_zero_permissions(self):
        self.assertTrue(compare(doc(),doc())["matches"])

    def test_invalid_ranges_and_wildcards(self):
        for item in [row(0,1),row(1,65536),row(9,8),row(True,5),row(1,1,src="*"),
                     row(1,1,proto="any"),row(1,1,proto=[])]:
            with self.subTest(item=item),self.assertRaises(ValueError):
                normalized(doc(item))

    def test_endpoints_exhaustive_small_universe(self):
        def intervals(bits):
            return next(iter(normalized(doc(*(row(i,i) for i in bits))).values()),[])
        def expanded(rs):
            return {x for a,b in rs for x in range(a,b+1)}
        all_sets=[set(i for i,on in enumerate(bits,1) if on) for bits in itertools.product((0,1),repeat=5)]
        for a,b in itertools.product(all_sets,repeat=2):
            self.assertEqual(expanded(subtract(intervals(a),intervals(b))),a-b)

    def test_duplicate_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d,"bad.json");f.write_text('{"schema":"a","schema":"b"}',encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"duplicate"):
                load(f)

    def test_cli_drift_and_attribution(self):
        r=subprocess.run([sys.executable,str(ROOT/"segmentation.py"),"--approved",str(ROOT/"example-approved.json"),
                          "--export",str(ROOT/"example-export.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,1,r.stderr)
        self.assertIn("Adam Joseph Rivers",r.stderr)
        data=json.loads(r.stdout)
        self.assertEqual(len(data["unexpected_permissions"]),2)
        self.assertEqual(len(data["missing_permissions"]),1)

    def test_cli_match(self):
        f=str(ROOT/"example-approved.json")
        r=subprocess.run([sys.executable,str(ROOT/"segmentation.py"),"--approved",f,"--export",f],
                         capture_output=True,text=True,check=True)
        self.assertTrue(json.loads(r.stdout)["matches"])

    def test_cli_bad_input_no_partial_report(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d,"bad.json");f.write_text('{"effective_allows":[]}',encoding="utf-8")
            r=subprocess.run([sys.executable,str(ROOT/"segmentation.py"),"--approved",str(f),
                              "--export",str(ROOT/"example-export.json")],capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout),(2,""))
