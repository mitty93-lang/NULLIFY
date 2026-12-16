# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","DisclosureClock.py","policy.json",str(p),"--as-of","2026-12-16"],capture_output=True,text=True)
a=run("closed.json");assert a.returncode==0,a.stderr
b=run("held.json");assert b.returncode==1,b.stderr
assert json.loads(b.stdout)["cases"][0]["actions"]==["triage_recorded","overdue"]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";x=json.loads(Path("closed.json").read_text());ev=x["cases"][0]["events"]
 ev[0]["date"]="2026-12-04";ev[1]["date"]="2026-12-05";ev[2]["date"]="2026-12-06";ev[3]["date"]="2026-12-07";p.write_text(json.dumps(x))
 assert json.loads(run(p).stdout)["cases"][0]["late_history"]==["receipt_acknowledged"]
 ev.pop(2);p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("closed.json").stdout==a.stdout
print("Five shipped cases passed: staged closure, overdue triage, preserved late history, skipped approval rejected, deterministic rerun")
