# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
 ids=[f"policy-{i}" for i in range(12)]
 return dict(as_of="2028-02-29",policies=[dict(policy=k,owner="operations",revision="rev2",cadence_months=1) for k in ids],
  approvals=[dict(policy=k,revision="rev2",approver="governance",approved_on="2028-01-31",evidence="decision") for k in ids])
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
  x=sample();p=Path(d)/"governance"
  def run():
   p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("policy_cadence.py")),str(p)],capture_output=True,text=True,timeout=15)
   assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
   return r.returncode,json.loads(r.stdout)
  c,o=run();assert c==0 and len(o["schedule"])==12 and {q["due"] for q in o["schedule"]}=={"2028-02-29"}
  x["approvals"][0]["approved_on"]="2028-01-20";x["approvals"][1]["revision"]="old";x["approvals"][2]["approver"]="OPERATIONS"
  c,o=run();assert c==1 and o["held"]==3
  assert {q["state"] for q in o["schedule"]}=={"due_today","overdue","stale_revision","no_independent_approval"}
  print("12 monthly dates clipped correctly to leap day; overdue, stale revision and owner self-approval held.")
