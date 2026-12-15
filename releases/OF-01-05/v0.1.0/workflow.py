# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 return {"classes":["tenant","broker","management","console"],
 "edges":[["broker","management"],["management","console"]],
 "requirements":[dict(id="isolate",**{"from":"tenant","to":"console","reachable":False}),
                 dict(id="maintain",**{"from":"broker","to":"console","reachable":True})]}
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"design"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("plane_separation.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr and "management" not in r.stdout
   return r.returncode,json.loads(r.stdout)
  assert run()[0]==0
  x["edges"].append(["tenant","broker"])
  c,o=run();assert c==1 and o["checks"][0]["state"]=="isolation_failure"
  x["edges"].remove(["management","console"])
  c,o=run();assert c==1 and o["checks"][1]["state"]=="approved_access_missing"
  print("Declared isolation and maintenance pass; transitive exposure and missing maintenance independently held.")
