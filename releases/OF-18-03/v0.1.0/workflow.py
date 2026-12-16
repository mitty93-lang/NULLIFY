# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","PolicyRegression.py","oracle.json","baseline.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert json.loads(a.stdout)["review_queue"][0]["status"]=="improved"
b=run("held.json");assert b.returncode==1,b.stderr
q=json.loads(b.stdout);assert [x["status"] for x in q["review_queue"]]==["regressed","unpaired","improved"] and q["groups"]["review"]["missing"]==1
assert q["review_queue"][0]["candidate_failure"]=="unexpected_permission"
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";x=json.loads(Path("accepted.json").read_text());x["version"]="one";p.write_text(json.dumps(x));assert run(p).returncode==2
 x["version"]="two";x["results"].append(x["results"][0]);p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five cases passed: improvement, critical regression and missing pair, wrong version, duplicate case, deterministic recheck")
