# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","RecoveryEscort.py","plan.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
b=run("held.json");assert b.returncode==1,b.stderr
assert json.loads(b.stdout)["accounts"]==[{"account":"ACCOUNT-1","next_route":"AccountOwner","overdue":True,"state":"awaiting_owner_check"}]
assert run("retry.json").returncode==0
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";x=json.loads(Path("accepted.json").read_text());x["events"][2]["route"]="ProviderSupport";p.write_text(json.dumps(x))
 assert run(p).returncode==2
 x["events"][2]["route"]="AccountOwner";x["events"][2]["ticket"]="Other";p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Six cases passed: verified, owner pending, retry restores, wrong route, wrong ticket, deterministic recheck")
