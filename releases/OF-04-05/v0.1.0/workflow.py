# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 ids=[f"job-{i}" for i in range(20)]
 return dict(as_of="2026-12-15",plan=[dict(workload=k,target="new-role",legacy="old-role",deadline="2026-12-14",max_ttl_seconds=3600) for k in ids],
 receipts=[dict(workload=k,target="new-role",tested_on="2026-12-12",legacy_retired_on="2026-12-14",observed_ttl_seconds=3600,evidence="saved-report") for k in ids])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"review"
  def run():
   p.write_text(json.dumps(x))
   r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("identity_cutover.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["review"])==20
  x["receipts"][0]["target"]="unexpected";x["receipts"][1]["legacy_retired_on"]=None;x["receipts"][2]["observed_ttl_seconds"]=3601
  c,o=run();assert c==1 and o["held"]==3
  assert {f for r in o["review"] for f in r["flags"]}=={"wrong_identity","legacy_retirement_missing","lifetime_exceeds_limit"}
  print("20 cutover receipts accepted; wrong identity, overdue legacy retirement and excess lifetime held.")
