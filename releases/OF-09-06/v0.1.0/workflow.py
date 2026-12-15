# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 return [dict(release=f"release-{i}",phase=p,actor=a,time=100+n,sha256=hashlib.sha256(bytes([i])).hexdigest())
  for i in range(12) for n,(p,a) in enumerate(zip(("build","review","publish"),("builder","auditor","publisher")))]
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"saved"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("release_sequence.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["checks"])==12
  x[1].update(actor="BUILDER",time=100);x[5]["sha256"]="f"*64;x.pop(8)
  c,o=run();assert c==1 and o["held"]==3
  assert {f for q in o["checks"] for f in q["flags"]}=={"out_of_order","self_review","digest_changed","missing_phase"}
  print("12 release handovers passed; self-review/order errors, changed digest and absent phase blocked.")
