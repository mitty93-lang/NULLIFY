# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import subprocess,sys,json,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","QueueBlueprint.py","previous.json",str(p),"cases.json"],capture_output=True,text=True)
a=run("candidate.json");assert a.returncode==0,a.stderr
q=json.loads(a.stdout);assert q["cases"][0]["candidate"]["due"]=="2026-12-16T00:10:00Z"
b=run("held.json");assert b.returncode==1,b.stderr
q=json.loads(b.stdout);assert q["cases"][0]["findings"]==["wrong_queue","late_deadline"] and q["unexercised_changes"]==[["unexercised","urgent"]]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad.json";x=json.loads(Path("candidate.json").read_text());x["previous_version"]="other";p.write_text(json.dumps(x))
 assert run(p).returncode==2
 x["previous_version"]="one";x["rules"].append(x["rules"][0]);p.write_text(json.dumps(x))
 assert run(p).returncode==2
assert run("candidate.json").stdout==a.stdout
print("Five packaged workflow cases passed: approved replay, incorrect routing/deadline and missing exercise, version mismatch, route ambiguity, deterministic rerun")
