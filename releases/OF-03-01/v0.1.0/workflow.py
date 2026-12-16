# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","SegmentChange.py","approved.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
b=run("held.json");assert b.returncode==1,b.stderr
q=json.loads(b.stdout);assert q["flags"]==["rollback_review_required"]
assert {r["id"]:r["observed"] for r in q["checks"]}=={"boundary":None,"service":"failed"}
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";x=json.loads(Path("accepted.json").read_text());x["observations"][0]["reviewer"]="O";p.write_text(json.dumps(x));assert run(p).returncode==1
 x["changes"][0]["revision"]="unexpected";p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five cases passed: qualified change, rollback and degradation, operator evidence excluded, wrong revision rejected, deterministic recheck")
