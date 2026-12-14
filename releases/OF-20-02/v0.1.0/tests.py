import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
DOC=json.loads((HERE/"example.json").read_text(encoding="utf-8"))
class CLI(unittest.TestCase):
    def setUp(self):self.d=copy.deepcopy(DOC)
    def run_cli(self):
        with tempfile.TemporaryDirectory() as w:
            f=Path(w)/"register.json"
            f.write_text(json.dumps(self.d),encoding="utf-8")
            p=subprocess.run([sys.executable,str(HERE/"succession_desk.py"),str(f)],capture_output=True,text=True,timeout=20)
        return p,json.loads(p.stdout) if p.stdout else {}
    def test_normal_ignores_draft(self):
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["open_decisions"][0]["revision"],2)
    def test_stale_ack(self):
        self.d["acknowledgements"][0]["revision"]=1
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertIn("current_revision_not_acknowledged",p.stdout)
    def test_wrong_owner(self):
        self.d["acknowledgements"][0]["successor"]="incorrect"
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertIn("wrong_receiving_owner",p.stdout)
    def test_passed_deadline(self):
        self.d["as_of"]="2027-01-01"
        self.assertIn("deadline_passed",self.run_cli()[0].stdout)
    def test_unknown_revision(self):
        self.d["acknowledgements"][0]["revision"]=99
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_closed(self):
        self.d["decisions"][1]["state"]="closed"
        self.assertEqual(self.run_cli()[1]["open_decisions"],[])
    def test_reversed_date(self):
        self.d["decisions"][2]["dated"]="2026-11-01"
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_scale(self):
        self.d["acknowledgements"]=[]
        self.d["decisions"]=[dict(self.d["decisions"][0],id="entry-"+str(i)) for i in range(3500)]
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertEqual(o["dispositions"]["review"],3500)
if __name__=="__main__":
    unittest.main()
