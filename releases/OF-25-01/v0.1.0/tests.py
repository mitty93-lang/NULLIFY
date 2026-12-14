import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
B=Path(__file__).resolve().parent
D=json.loads((B/"example.json").read_text(encoding="utf-8"))
class CLI(unittest.TestCase):
    def setUp(self): self.doc=copy.deepcopy(D)
    def run_cli(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"data.json"
            f.write_text(json.dumps(self.doc),encoding="utf-8")
            p=subprocess.run([sys.executable,str(B/"boundary_docket.py"),str(f)],capture_output=True,text=True,timeout=20)
        return p,json.loads(p.stdout) if p.stdout else {}
    def test_full_shared(self):
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["matrix"][0]["review_state"],"evidence_ready")
    def test_missing_shared_party(self):
        self.doc["controls"][0]["agency_refs"]=[]
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertEqual(o["matrix"][0]["issues"][0]["party"],"agency")
    def test_cross_boundary(self):
        self.doc["evidence"][0]["boundary"]="wrong-cloud"
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertIn("scope_mismatch",p.stdout)
    def test_other_service(self):
        self.doc["evidence"][0]["service"]="wrong-service"
        self.assertEqual(self.run_cli()[0].returncode,1)
    def test_evidence_expired(self):
        self.doc["as_of"]="2027-01-01"
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertIn("outside_valid_record_period",p.stdout)
    def test_expiration_boundary(self):
        self.doc["as_of"]="2026-12-31"
        self.assertEqual(self.run_cli()[0].returncode,0)
    def test_duplicate_reference(self):
        self.doc["controls"][0]["provider_refs"]*=2
        p,o=self.run_cli()
        self.assertEqual(p.returncode,2)
        self.assertFalse(o)
    def test_unknown_reference(self):
        self.doc["controls"][0]["provider_refs"]=["missing"]
        p,o=self.run_cli()
        self.assertEqual(p.returncode,1)
        self.assertIn("unknown_reference",p.stdout)
    def test_scale(self):
        g=self.doc.copy()
        self.doc["controls"]=[]
        self.doc["evidence"]=[]
        for i in range(2200):
            k=f"control-{i}"
            self.doc["controls"].append(dict(g["controls"][0],id=k,provider_refs=[k+"p"],agency_refs=[k+"a"]))
            self.doc["evidence"].extend([dict(g["evidence"][0],id=k+"a",control=k),dict(g["evidence"][1],id=k+"p",control=k)])
        p,o=self.run_cli()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["reviewed"],2200)
if __name__=="__main__":
    unittest.main()
