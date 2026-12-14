import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
DOC=json.loads((HERE/"example.json").read_text(encoding="utf-8"))
class CLI(unittest.TestCase):
    def setUp(self):self.d=copy.deepcopy(DOC)
    def run_cmd(self):
        with tempfile.TemporaryDirectory() as q:
            f=Path(q)/"registry.json"
            f.write_text(json.dumps(self.d),encoding="utf-8")
            p=subprocess.run([sys.executable,str(HERE/"support_span.py"),str(f)],capture_output=True,text=True,timeout=20)
        return p,json.loads(p.stdout) if p.stdout else {}
    def test_mapped_transition(self):
        p,o=self.run_cmd()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["results"][0]["disposition"],"monitor")
    def test_late_upgrade(self):
        self.d["inventory"][0]["upgrade"]["change_on"]="2027-01-05"
        p,o=self.run_cmd()
        self.assertEqual(p.returncode,1)
        self.assertIn("change_after_current_support",o["results"][0]["issues"])
    def test_short_target(self):
        self.d["commitments"][1]["ends"]="2027-01-15"
        p,o=self.run_cmd()
        self.assertEqual(p.returncode,1)
        self.assertIn("target_support_window_insufficient",o["results"][0]["issues"])
    def test_unknown_installed(self):
        self.d["inventory"][0]["installed"]="unknown"
        self.assertEqual(self.run_cmd()[1]["results"][0]["support_status"],"unknown")
    def test_missing_upgrade(self):
        self.d["inventory"][0]["upgrade"]=None
        self.assertEqual(self.run_cmd()[0].returncode,1)
    def test_duplicate(self):
        self.d["commitments"]+=self.d["commitments"]
        self.assertEqual(self.run_cmd()[0].returncode,2)
    def test_inclusive_end(self):
        self.d["as_of"]="2026-12-31"
        self.assertEqual(self.run_cmd()[1]["results"][0]["support_status"],"ending_soon")
    def test_scale(self):
        self.d["inventory"]=[dict(self.d["inventory"][0],asset="asset-"+str(i)) for i in range(5000)]
        p,o=self.run_cmd()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["dispositions"]["monitor"],5000)
if __name__=="__main__":
    unittest.main()
