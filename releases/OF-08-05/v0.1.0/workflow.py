# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 scope=[dict(build=f"build-{i}",control=c,remediated_at=100) for i in range(6) for c in ("local-storage-policy","logging-policy")]
 return dict(as_of=1000,scope=scope,retests=[dict(build=r["build"],control=r["control"],tested_at=100,result="pass",evidence="local-proof") for r in scope])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"assessment"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("version_retest.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["reviews"])==12
  x["retests"][0]["tested_at"]=99;x["retests"][1]["result"]="fail";x["retests"].pop(2)
  c,o=run();assert c==1 and o["held"]==3
  assert {q["state"] for q in o["reviews"]}=={"accepted","stale_retest","failed_retest","missing_retest"}
  print("12 exact-build retests accepted; stale, failed, and missing evidence held without cross-version inference.")
