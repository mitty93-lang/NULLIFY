# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","EnrollReview.py","approved.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
b=run("held.json");assert b.returncode==1,b.stderr
x,y,z=json.loads(b.stdout)["decisions"]
assert x["findings"]==["stale_observation","wrong_profile","not_enrolled","required_apps_missing"] and x["missing_managed_apps"]==["work-client"]
assert y["findings"]==["missing_observation"] and z["findings"]==["unrecognized_device"]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";x=json.loads(Path("accepted.json").read_text());x["observations"][1]["observed"]="2026-12-17";p.write_text(json.dumps(x))
 assert run(p).returncode==2
 x["observations"][1]["observed"]="2026-12-15";x["observations"][1]["id"]="DEVICE-A";p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five cases passed: enrolled fleet, missing/stale/unrecognized and wrong-profile holds, future record, duplicate device, deterministic recheck")
