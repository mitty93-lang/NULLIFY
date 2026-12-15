# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 b=[f"boundary-{i}" for i in range(12)]
 return dict(boundaries=b,requirements=[dict(boundary=k,control="approval-flow",min_passes=2) for k in b],
  receipts=[dict(boundary=k,control="approval-flow",receipt=f"{k}-{j}",verdict="pass") for k in b for j in range(2)])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"design"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("control_trace.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["reviews"])==12
  x["receipts"][0]["verdict"]="fail";x["receipts"].pop(2);x["boundaries"].append("not-reviewed")
  c,o=run();assert c==1 and o["held"]==3
  assert o["unscoped_boundaries"]==["not-reviewed"] and {r["status"] for r in o["reviews"]}=={"accepted","failed_evidence","missing_passes"}
  print("12 controls passed with two receipts each; rejected failed/missing evidence and unreviewed boundary.")
