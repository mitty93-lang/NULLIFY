# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 a=[f"sender-{i}" for i in range(12)];tests=["spf","dkim","alignment"]
 return dict(revision="r2",required_tests=tests,authorized=a,inventory=a[:],receipts=[
  dict(sender=k,test=t,revision="r2",result="pass",receipt="saved-test") for k in a for t in tests])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"rollout"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("sender_roster.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["senders"])==12
  x["receipts"][0]["revision"]="r1";x["receipts"][3]["result"]="fail";x["inventory"].append("unapproved")
  c,o=run();assert c==1 and o["held"]==3
  assert {f for y in o["senders"] for f in y["flags"]}=={"stale_test:spf","failed_test:spf","unapproved_sender"}
  print("12 authorized senders and 36 saved tests clear; stale, failing and unapproved sender evidence held.")
