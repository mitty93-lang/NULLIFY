# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import subprocess,sys,json,tempfile
from pathlib import Path
def run(path):
 return subprocess.run([sys.executable,"-I","BrandCase.py","routing.json",str(path),"--as-of","2026-12-16"],capture_output=True,text=True)
r=run("resolved.json");assert r.returncode==0,r.stderr
assert json.loads(r.stdout)["cases"][0]["status"]=="resolved"
p=run("pending.json");assert p.returncode==1,p.stderr
assert json.loads(p.stdout)["cases"][0]["actions"]==["overdue","verify_outcome"]
with tempfile.TemporaryDirectory() as d:
 a=Path(d)/"input";s=json.loads(Path("resolved.json").read_text());c=s["cases"][0]
 c["events"].append({"date":"2026-12-11","kind":"reopened","ref":"REF3"})
 a.write_text(json.dumps(s));q=run(a);assert q.returncode==1 and json.loads(q.stdout)["cases"][0]["status"]=="open"
 c["events"]=c["events"][2:3]
 a.write_text(json.dumps(s));assert run(a).returncode==2
assert run("resolved.json").stdout==r.stdout
print("Five packaged cases passed: verified resolution, overdue request, reopening, premature closure, deterministic retest")
