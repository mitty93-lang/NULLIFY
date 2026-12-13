# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import csv,io,json,subprocess,sys,unittest
from pathlib import Path

import function_sentry as w

HERE=Path(__file__).resolve().parent
RAW=(HERE/"example-export.json").read_bytes()
POL=(HERE/"example-policy.json").read_bytes()
BLD=json.loads(RAW)
WHEN="2026-12-13"

def encode(obj):
    return json.dumps(obj).encode()

class Policy(unittest.TestCase):
    def test_full_example(self):
        r=w.analyze(RAW,POL,WHEN)
        self.assertEqual(r,json.loads((HERE/"example-result.json").read_bytes()))
        self.assertEqual(r["states"],{"pass":1,"fail":1,"unknown":1})
    def test_policy_cutoff_inclusive(self):
        a=BLD["Functions"][1]
        self.assertEqual(w.analyze(encode(a),POL,"2026-12-01")["rows"][0]["checks"]["runtime_not_past_policy_date"],"pass")
        self.assertEqual(w.analyze(encode(a),POL,"2026-12-02")["rows"][0]["checks"]["runtime_not_past_policy_date"],"fail")
    def test_undeclared_runtime(self):
        a=BLD["Functions"][0]|{"Runtime":"custom"}
        self.assertIn("approved_runtime",w.analyze(encode(a),POL,WHEN)["rows"][0]["failed_checks"])
    def test_image_does_not_invent_runtime(self):
        a=BLD["Functions"][0]|{"PackageType":"Image","Runtime":None}
        row=w.analyze(encode(a),POL,WHEN)["rows"][0]
        self.assertEqual(row["failed_checks"],["container_image_approved"])
        self.assertNotIn("approved_runtime",row["checks"])
    def test_pagination_keeps_continuation_secret(self):
        res=w.analyze(encode(BLD|{"NextMarker":"private-marker"}),POL,WHEN)
        self.assertTrue(res["export_has_continuation"])
        self.assertNotIn("private-marker",json.dumps(res))
    def test_secret_environment_and_arns_are_not_echoed(self):
        a=BLD["Functions"][0]|{"Environment":{"Variables":{"TOKEN":"private-example"}},"Role":"hidden-role","KMSKeyArn":"arn:other:secret"}
        s=json.dumps(w.analyze(encode(a),POL,WHEN))
        for item in ["private-example","hidden-role","arn:other:secret"]:self.assertNotIn(item,s)
    def test_kms_and_vpc_presence(self):
        p=json.loads(POL)|{"require_customer_kms":True,"require_vpc":True}
        a=BLD["Functions"][0]|{"KMSKeyArn":"arn:aws:kms:us-east-1:012345678910:key/0c639766-8736-44b2-8444-7cbba6e26151","VpcConfig":{"VpcId":"vpc-11112222"}}
        r=w.analyze(encode(a),encode(p),WHEN)["rows"][0]
        self.assertEqual(r["status"],"pass")
        a["KMSKeyArn"]="arn:bogus"
        self.assertIn("customer_kms_configured",w.analyze(encode(a),encode(p),WHEN)["rows"][0]["failed_checks"])
    def test_source_duplicate_collapse_and_conflict(self):
        a=BLD["Functions"][0]
        pair={"Functions":[a,a|{"Environment":{"Variables":{"x":"Z"}}}]}
        self.assertEqual(w.analyze(encode(pair),POL,WHEN)["functions"],1)
        with self.assertRaises(ValueError):
            w.analyze(encode({"Functions":[a,a|{"Runtime":"python3.11"}]}),POL,WHEN)
    def test_qualified_function_ids(self):
        a=BLD["Functions"][1]
        b=a|{"FunctionArn":a["FunctionArn"]+":3"}
        rows=w.analyze(encode({"Functions":[a,b]}),POL,WHEN)["rows"]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["function_arn"],a["FunctionArn"])
        with self.assertRaises(ValueError):
            w.analyze(encode(b|{"Version":"4"}),POL,WHEN)
    def test_policy_bounds(self):
        q=json.loads(POL)
        for bad in (q|{"max_timeout_seconds":True},q|{"min_memory_mb":2},q|{"runtimes":{"bad runtime":None}},q|{"unknown":True}):
            with self.subTest(policy=bad),self.assertRaises(ValueError):
                w.analyze(RAW,encode(bad),WHEN)
        with self.assertRaises(ValueError):
            w.analyze(RAW,b'{"runtimes":{},"runtimes":{}}',WHEN)
    def test_csv_pipeline(self):
        r=subprocess.run([sys.executable,str(HERE/"function_sentry.py"),str(HERE/"example-export.json"),
                         str(HERE/"example-policy.json"),"--as-of",WHEN,"--format","csv"],capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        rows=list(csv.DictReader(io.StringIO(r.stdout)))
        self.assertEqual({a["status"] for a in rows},{"pass","fail","unknown"})
        self.assertIn(w.ATTR,r.stderr)
    def test_10k_functions(self):
        rows=[BLD["Functions"][0]|{"FunctionArn":f"arn:aws:lambda:us-east-1:012345678910:function:docs-{n}"} for n in range(10000)]
        self.assertEqual(w.analyze(encode({"Functions":rows}),POL,WHEN)["states"]["pass"],10000)
    def test_empty_export_never_looks_complete(self):
        r=w.analyze(b'{"Functions":[]}',POL,WHEN)
        self.assertEqual(r["functions"],0)
