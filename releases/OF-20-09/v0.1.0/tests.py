import json,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
class CLI(unittest.TestCase):
 def setUp(self):self.d=json.loads((HERE/"example.json").read_text())
 def cli(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"source.json";p.write_text(json.dumps(self.d))
   r=subprocess.run([sys.executable,str(HERE/"board_question.py"),str(p)],capture_output=True,text=True,timeout=15)
   return r.returncode,json.loads(r.stdout) if r.stdout else {}
 def test_open(self):
  rc,o=self.cli();self.assertEqual(rc,1);self.assertEqual(len(o["docket"][0]["questions"]),2)
 def test_complete(self):
  self.d["risks"][0].update(evidence_date="2026-12-12",response={"dated":"2026-12-12","approved":True,"record":"decision"})
  self.assertEqual(self.cli()[0],0)
 def test_below_material(self):
  self.d["risks"][0]["severity"]=3
  self.assertEqual(self.cli()[0],0)
 def test_stale_response(self):
  self.d["risks"][0].update(evidence_date="2026-12-12",response={"dated":"2026-12-11","approved":False,"record":"decision"})
  self.assertEqual({q["reason"] for q in self.cli()[1]["docket"][0]["questions"]},{"response_stale","response_unapproved"})
 def test_duplicate(self):
  self.d["risks"]*=2
  self.assertEqual(self.cli()[0],2)
 def test_scale(self):
  self.d["risks"]=[dict(self.d["risks"][0],id="risk-"+str(i)) for i in range(2200)]
  self.assertEqual(len(self.cli()[1]["docket"]),2200)
if __name__=="__main__":unittest.main()
