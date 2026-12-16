# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","RetainerReadiness.py","contract.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert json.loads(a.stdout)["remaining_minutes"]==360
b=run("held.json");assert b.returncode==1,b.stderr
q=json.loads(b.stdout);assert q["remaining_minutes"]==155 and q["scenarios"][0]["findings"]==["late_ack"]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"x";x=json.loads(Path("accepted.json").read_text());x["as_of"]="2027-01-01T00:00:00Z";p.write_text(json.dumps(x))
 assert run(p).returncode==1
 x["usage"].append(x["usage"][0]);p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five workflow cases passed: ready, budget and acknowledgement hold, expiry, duplicate receipt, deterministic recheck")
