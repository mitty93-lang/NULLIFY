import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
EX=json.loads((HERE/"example.json").read_text(encoding="utf-8"))
class CLI(unittest.TestCase):
    def setUp(self):self.x=copy.deepcopy(EX)
    def run_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"register.json"
            f.write_text(json.dumps(self.x),encoding="utf-8")
            p=subprocess.run([sys.executable,str(HERE/"renewal_desk.py"),str(f)],text=True,capture_output=True,timeout=20)
        return p,json.loads(p.stdout) if p.stdout else {}
    def test_pending_overdue(self):
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertEqual(o["overdue_tasks"],1)
    def test_due_today(self):
        self.x["as_of"]="2026-12-01"
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["renewals"][0]["tasks"][0]["status"],"due_soon")
    def test_historical_late_completion(self):
        self.x["renewals"][0]["tasks"][0].update(completed_on="2026-12-02",record="saved-receipt")
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0)
        self.assertEqual(o["renewals"][0]["tasks"][0]["status"],"done_late")
    def test_future_completion(self):
        self.x["renewals"][0]["tasks"][0].update(completed_on="2026-12-15",record="saved-receipt")
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_pending_cannot_have_receipt(self):
        self.x["renewals"][0]["tasks"][0]["record"]="saved-receipt"
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_date_parsing(self):
        self.x["renewals"][0]["expiration"]="2026-02-29"
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_duplicate(self):
        self.x["renewals"]*=2
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_scale(self):
        self.x["renewals"]=[dict(self.x["renewals"][0],id="renew-"+str(i)) for i in range(2000)]
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertEqual(o["overdue_tasks"],2000)
if __name__=="__main__":
    unittest.main()
