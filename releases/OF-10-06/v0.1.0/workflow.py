# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","CloudGrantRetest.py","plan.json","before.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert {x["state"] for x in json.loads(a.stdout)["changes"]}=={"revoked","authorized_addition"}
b=run("held.json");assert b.returncode==1,b.stderr
assert {x["state"] for x in json.loads(b.stdout)["changes"]}=={"approved_addition_missing","required_grant_lost","revocation_not_observed","unapproved_new_grant"}
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";x=json.loads(Path("accepted.json").read_text());x["complete"]=False;p.write_text(json.dumps(x))
 c=run(p);assert c.returncode==1 and json.loads(c.stdout)["reason"]=="incomplete_scope"
 x["complete"]=True;x["reviewer"]="Operations";p.write_text(json.dumps(x));assert run(p).returncode==2
 x["reviewer"]="Assurance";x["observed"]="2026-12-16T10:04:00Z";p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Six cases passed: intended remediation, residual/new/lost access holds, incomplete scope, self-review, stale collection, deterministic retest")
