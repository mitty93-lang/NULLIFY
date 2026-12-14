import json,subprocess,sys,tempfile,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class CLI(unittest.TestCase):
    def setUp(self):self.x=json.loads((P/"example.json").read_text())
    def run_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.json";p.write_text(json.dumps(self.x))
            r=subprocess.run([sys.executable,str(P/"design_receipt.py"),str(p)],capture_output=True,text=True,timeout=20)
            return r.returncode,r.stdout
    def test_ready(self):self.assertEqual(self.run_cli()[0],0)
    def test_missing(self):
        self.x["requirements"][0]["evidence"]=None
        self.assertIn("missing_evidence",self.run_cli()[1])
    def test_independent(self):
        self.x["requirements"][0]["reviewer"]="PLATFORM"
        self.assertIn("not_independent",self.run_cli()[1])
    def test_unknown(self):
        self.x["decisions"][0]["requirements"]=["other"]
        self.assertIn("unknown_requirement",self.run_cli()[1])
    def test_duplicate(self):
        self.x["decisions"]*=2;self.assertEqual(self.run_cli()[0],2)
    def test_scale(self):
        self.x["decisions"]=[dict(self.x["decisions"][0],id="D"+str(i)) for i in range(2500)]
        self.assertEqual(len(json.loads(self.run_cli()[1])["decisions"]),2500)
if __name__=="__main__":unittest.main()
