import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).parent
class CLI(unittest.TestCase):
    def setUp(self): self.x=json.loads((ROOT/"example.json").read_text())
    def run_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"records.json";p.write_text(json.dumps(self.x))
            r=subprocess.run([sys.executable,str(ROOT/"spec_window.py"),str(p)],capture_output=True,text=True,timeout=20)
            return r.returncode,json.loads(r.stdout) if r.stdout else None
    def test_open(self):
        rc,o=self.run_cli(); self.assertEqual(rc,0);self.assertEqual(o["drafts"][0]["status"],"open")
    def test_closed(self):
        self.x["as_of"]="2026-12-31";self.assertEqual(self.run_cli()[1]["drafts"][0]["status"],"closed")
    def test_missing(self):
        self.x["versions"].pop(0);self.assertEqual(self.run_cli()[0],2)
    def test_duplicate(self):
        self.x["versions"]*=2;self.assertEqual(self.run_cli()[0],2)
    def test_early_published(self):
        self.x["versions"][1]["published"]="2026-12-10"; self.assertEqual(self.run_cli()[0],2)
    def test_scale(self):
        self.x["versions"]=[dict(x,spec="topic-"+str(i)) for i in range(1000) for x in self.x["versions"]]
        self.assertEqual(len(self.run_cli()[1]["current"]),1000)
if __name__=="__main__": unittest.main()
