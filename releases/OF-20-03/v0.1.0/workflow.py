# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 return dict(capacity=1,controls=[dict(id="access",current=0,target=2,depends=["inventory"]),
 dict(id="audit",current=1,target=2,depends=["access"]),dict(id="inventory",current=0,target=1,depends=[])])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"plan"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("maturity_steps.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r
  r=run();assert r.returncode==0 and [w["controls"][0]["id"] for w in json.loads(r.stdout)["waves"]]==["inventory","access","audit"]
  x["controls"][2]["depends"]=["audit"]
  r=run();assert r.returncode==2 and "cycle" in r.stderr
  print("Three declared improvements scheduled dependency-first; unresolved cycle rejected with no roadmap.")
