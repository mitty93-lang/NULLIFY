# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 return dict(requirements=[dict(role="night",start=100,end=300),dict(role="coordination",start=120,end=200)],
 staffing=[dict(role="night",start=60,end=180,receipt="r1"),dict(role="night",start=150,end=240,receipt="r2"),
           dict(role="night",start=240,end=320,receipt="r3"),dict(role="coordination",start=120,end=200,receipt="r4")])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"plan"
  def run():
   p.write_text(json.dumps(x))
   r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("duty_coverage.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and sum(q["covered_minutes"] for q in o["roles"])==280
  x["staffing"][2]["start"]=256;x["staffing"].pop()
  c,o=run();assert c==1 and o["held"]==2
  assert [r["gaps"] for r in o["roles"]]==[[[120,200]],[[240,256]]]
  print("280 minutes covered without double count; exact 80-minute absent role and 16-minute handover gap held.")
