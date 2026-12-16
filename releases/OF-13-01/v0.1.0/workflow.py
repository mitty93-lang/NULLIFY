# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","ExposureRollup.py","scope.json","prior.json",str(p)],capture_output=True,text=True)
a=run("current.json");assert a.returncode==0,a.stderr
r=json.loads(a.stdout);assert r["complete_assets"]==3
assert {x["finding"]:x["state"] for x in r["rows"]}=={"F1":"not_observed","F2":"persisting","F3":"not_observed","F4":"new","F5":"first_observed"}
b=run("held.json");assert b.returncode==1,b.stderr
r=json.loads(b.stdout);assert {x["coverage"] for x in r["coverage_gaps"]}=={"failed","missing"}
assert next(x for x in r["rows"] if x["finding"]=="F3")["state"]=="coverage_gap"
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";s=json.loads(Path("current.json").read_text());s["scope"]="other";p.write_text(json.dumps(s))
 assert run(p).returncode==2
 s["scope"]="DEMO";s["assets"].append(s["assets"][0]);p.write_text(json.dumps(s));assert run(p).returncode==2
assert run("current.json").stdout==a.stdout
print("Five extracted workflow cases passed: verified comparison, failed/missing coverage, scope mismatch, duplicate assets, deterministic recovery")
