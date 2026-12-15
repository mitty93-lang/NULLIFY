# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 a=[dict(asset=f"asset-{i}",zone="zone-a" if i<10 else "zone-b",restrictions=["approval-required","window-bound"]) for i in range(20)]
 return dict(approved=a,observed=[dict(r,restrictions=r["restrictions"][:]) for r in a])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"review"
  def run():
   p.write_text(json.dumps(x))
   r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("zone_register.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["assets"])==20
  x["observed"][0]["zone"]="wrong";x["observed"][1]["restrictions"].pop();x["observed"].pop(2)
  c,o=run();assert c==1 and o["held"]==3
  assert {a for r in o["assets"] for a in r["flags"]}=={"missing_asset","zone_mismatch","missing_restriction"}
  print("20 saved assets reconciled; wrong zone, missing restriction and absent asset each held.")
