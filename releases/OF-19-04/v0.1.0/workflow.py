# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,os,subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
def run(evidence, as_of="2026-12-16T00:30:00Z",policy="policy.json"):
 return subprocess.run([sys.executable,"-I",str(base/"OpsHandoff.py"),str(base/policy),str(base/evidence),"--as-of",as_of],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert json.loads(a.stdout)["decision"]=="ready"
b=run("held.json");assert b.returncode==1,b.stderr
assert [x["findings"] for x in json.loads(b.stdout)["items"]]==[["missing"],["wrong_channel"],["late_acknowledgement"]]
c=run("accepted.json","2026-12-17T00:30:00Z");assert c.returncode==1 and all("stale" in i["findings"] for i in json.loads(c.stdout)["items"])
d=run("accepted.json","2026-12-15T11:59:59Z");assert d.returncode==2 and not d.stdout
with tempfile.TemporaryDirectory() as t:
 p=Path(t)/"bad.json";p.write_text('{"schema":1,"schema":1,"observations":[]}')
 e=run(p);assert e.returncode==2 and "duplicate JSON key" in e.stderr
assert run("accepted.json").stdout==a.stdout
assert "Adam Joseph Rivers" in a.stderr
print("6 isolated CLI workflow checks passed: ready, three differentiated holds, stale, future, duplicate-key and deterministic recovery")
