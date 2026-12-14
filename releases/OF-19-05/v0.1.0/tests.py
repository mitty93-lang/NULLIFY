import copy,json,unittest,tempfile,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DOC=json.loads((ROOT/"example.json").read_text(encoding="utf-8"))

class CLI(unittest.TestCase):
    def setUp(self):
        self.doc=copy.deepcopy(DOC)
    def call(self,*args,raw=None):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"metrics.json"
            p.write_text(raw if raw is not None else json.dumps(self.doc),encoding="utf-8")
            r=subprocess.run([sys.executable,str(ROOT/"tenant_brief.py"),str(p),*args],capture_output=True,text=True,timeout=15)
        return r,json.loads(r.stdout) if r.stdout else {}
    def test_default_denies_unscoped_output(self):
        r,o=self.call()
        self.assertEqual(r.returncode,2)
        self.assertFalse(o)
    def test_tenant_isolation(self):
        r,o=self.call("--tenant","north")
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(o["tenant"],"North")
        self.assertNotIn("South",r.stdout)
        self.assertEqual(o["review_queue"],"priority")
    def test_aggregate_no_tenant_ids(self):
        r,o=self.call("--fleet")
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(o["tenant_count"],5)
        self.assertEqual(o["counts"]["open"],sum(x["open"] for x in self.doc["tenants"]))
        for x in self.doc["tenants"]:
            self.assertNotIn(x["tenant"],r.stdout)
    def test_small_cohort_output(self):
        self.doc["tenants"].pop()
        r,o=self.call("--fleet")
        self.assertEqual(r.returncode,1)
        self.assertEqual(set(o),{"schema","period","status","minimum_tenants"})
    def test_case_duplicate(self):
        self.doc["tenants"].append(dict(self.doc["tenants"][0], tenant="nOrTh"))
        self.assertEqual(self.call("--fleet")[0].returncode,2)
    def test_invalid_count(self):
        self.doc["tenants"][0]["open"]=True
        self.assertEqual(self.call("--tenant","North")[0].returncode,2)
    def test_reject_sensitive_input_field(self):
        self.doc["tenants"][0]["ticket_title"]="excluded"
        r,o=self.call("--fleet")
        self.assertEqual(r.returncode,2)
        self.assertFalse(o)
        self.assertNotIn("excluded",r.stderr)
    def test_no_implicit_fallback(self):
        r,o=self.call("--tenant","unlisted")
        self.assertEqual(r.returncode,2)
        self.assertFalse(o)
    def test_scale(self):
        self.doc["tenants"]=[dict(self.doc["tenants"][0],tenant="customer-"+str(i)) for i in range(6000)]
        r,o=self.call("--fleet")
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(o["tenant_count"],6000)
        self.assertEqual(o["counts"]["open"],12000)

if __name__=="__main__":
    unittest.main()
