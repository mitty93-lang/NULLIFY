import json,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
class CLI(unittest.TestCase):
 def setUp(self):self.d=json.loads((HERE/"example.json").read_text())
 def cli(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"source.json";p.write_text(json.dumps(self.d))
   r=subprocess.run([sys.executable,str(HERE/"lesson_route.py"),str(p)],capture_output=True,text=True,timeout=15)
   return r.returncode,json.loads(r.stdout) if r.stdout else {}
 def test_current(self):self.assertEqual(self.cli()[0],0)
 def test_expired(self):
  self.d["courses"]["basics"]["valid_days"]=1
  self.assertEqual(self.cli()[1]["assignments"][0]["state"],"expired")
 def test_old_version(self):
  self.d["completions"][0]["version"]=1
  self.assertEqual(self.cli()[1]["assignments"][0]["state"],"superseded")
 def test_future(self):
  self.d["completions"][0]["date"]="2027-01-01"
  self.assertEqual(self.cli()[0],2)
 def test_duplicate(self):
  self.d["completions"]*=2
  self.assertEqual(self.cli()[0],2)
 def test_scale(self):
  self.d["people"].update({"staff-x"+str(i):"ops" for i in range(3000)})
  self.assertEqual(self.cli()[1]["needs_action"],3000)
if __name__=="__main__":unittest.main()
