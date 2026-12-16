# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(log):
 return subprocess.run([sys.executable,"-I","DrillRelay.py","plan.json",log],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert [x["elapsed_minutes"] for x in json.loads(a.stdout)["handoffs"]]==[5,7]
b=run("held.json");assert b.returncode==1,b.stderr
assert [x["findings"] for x in json.loads(b.stdout)["handoffs"]]==[["late_acceptance"],["wrong_recipient","predecessor_not_cleared"]]
with tempfile.TemporaryDirectory() as t:
 p=Path(t)/"x.json";p.write_text('{"exercise":"wrong","schema":1,"events":[]}')
 assert run(str(p)).returncode==2
 p.write_text('{"exercise":"DRILL-DEMO","schema":1,"events":[]}')
 c=run(str(p));assert c.returncode==1
 assert all(r["findings"]==["missing_send","missing_accept"] for r in json.loads(c.stdout)["handoffs"])
assert run("accepted.json").stdout==a.stdout
print("Five packaged workflow cases passed: verified chain, failed chain, wrong exercise, missing evidence, deterministic retest")
