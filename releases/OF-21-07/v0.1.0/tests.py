import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
EX=json.loads((HERE/"example.json").read_text(encoding="utf-8"))
class CLI(unittest.TestCase):
    def setUp(self):self.x=copy.deepcopy(EX)
    def run_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"register.json"
            p.write_text(json.dumps(self.x),encoding="utf-8")
            r=subprocess.run([sys.executable,str(HERE/"witness_matrix.py"),str(p)],capture_output=True,text=True,timeout=20)
        return r,json.loads(r.stdout) if r.stdout else {}
    def test_two_vendors(self):
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["checks"][0]["independently_witnessed_organizations"],2)
    def test_self_review(self):
        self.x["results"][0]["reviewer"]="ORGa"
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertIn("self_review",p.stdout)
    def test_failure(self):
        self.x["checks"][0]["min_organizations"]=1
        self.x["results"][0]["outcome"]="fail"
        self.assertEqual(self.run_cli()[1]["checks"][0]["status"],"failed")
    def test_vendor_overlap(self):
        self.x["implementations"][1]["organization"]="ORGa"
        self.assertEqual(self.run_cli()[1]["checks"][0]["status"],"insufficient")
    def test_missing(self):
        self.x["results"]=[]
        self.assertEqual(self.run_cli()[0].returncode,1)
    def test_duplicate(self):
        self.x["results"]*=2
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_unknown(self):
        self.x["results"][0]["implementation"]="missing"
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_scale(self):
        self.x["checks"]=[dict(id="check-"+str(i),min_organizations=2) for i in range(1500)]
        self.x["results"]=[dict(x,check=c["id"]) for c in self.x["checks"] for x in self.x["results"]]
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(len(o["checks"]),1500)
if __name__=="__main__":
    unittest.main()
