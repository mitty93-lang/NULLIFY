# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 return dict(as_of=1000,max_age_seconds=100,suppliers={"trusted":"desk"},bulletins=[
  dict(supplier="trusted",case=f"case-{i}",revision=n,timestamp=800+100*n,status="closed" if n==2 else "open",evidence="receipt")
  for i in range(10) for n in (2,1)])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"plan"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("supplier_bulletin.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["cases"])==10
  for row in x["bulletins"]:
   if row["case"]=="case-0" and row["revision"]==2:row["status"]="monitoring"
   if row["case"]=="case-2":row["timestamp"]-=150
  x["bulletins"]=[r for r in x["bulletins"] if not(r["case"]=="case-1" and r["revision"]==1)]
  c,o=run();assert c==1 and o["held"]==3
  assert {q for r in o["cases"] for q in r["flags"]}=={"owner_followup","revision_gap","stale_bulletin"}
  print("10 complete supplier histories accepted; open monitoring, broken revision chain and stale bulletin held.")
