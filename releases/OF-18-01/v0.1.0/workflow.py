# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import subprocess,sys,json,tempfile
from pathlib import Path
def run(f):
 return subprocess.run([sys.executable,"-I","AgentEnvelope.py","approved.json",str(f)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
b=run("held.json");assert b.returncode==1,b.stderr
v=json.loads(b.stdout)["agents"][0];assert v["review_owner"]=="Release-Team" and v["findings"]==["owner_mismatch"]
assert {r["finding"] for r in v["routes"]}=={"missing_route","unapproved_route","approval_weakened"}
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"x";x=json.loads(Path("accepted.json").read_text());x["agents"][0]["routes"][0]["resource"]="*";p.write_text(json.dumps(x))
 assert run(p).returncode==2
 x["agents"][0]["routes"][0]["resource"]="public-catalogue";x["agents"].append(x["agents"][0]);p.write_text(json.dumps(x))
 assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five shipped workflow cases passed: matched, permission/ownership drift, wildcard rejection, duplicate rejection, fresh recheck")
