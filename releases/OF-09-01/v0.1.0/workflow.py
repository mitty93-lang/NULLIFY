# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import csv,io,json,subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
def run(current="current.json",rules="rules.json",*extra):
 return subprocess.run([sys.executable,"-I",str(base/"InventoryLink.py"),"prior.json",current,rules,*extra],cwd=base,capture_output=True,text=True)
r=run();assert r.returncode==0,r.stderr
j=json.loads(r.stdout)
assert {x["state"] for x in j["components"]}=={"added","removed","changed"}
assert len(j["sha256"]["current"])==64
b=run("current.json","hold.json");assert b.returncode==1,b.stderr
assert {i for row in json.loads(b.stdout)["components"] for i in row["findings"]}=={"unassigned","unplanned_removal"}
c=run("current.json","rules.json","--csv");assert c.returncode==0
assert list(csv.DictReader(io.StringIO(c.stdout)))[0]["component"]=="'=example"
with tempfile.TemporaryDirectory() as d:
 q=Path(d)/"bad.json";q.write_text('{"release":"old","release":"new"}')
 assert run(str(q)).returncode==2
 q.write_text('{"format":"inventory-link/1","release":"unexpected","components":[]}')
 assert run(str(q)).returncode==2
 q.write_text('{"format":"inventory-link/1","release":"new","components":[]}')
 assert run(str(q)).returncode==1
assert run().stdout==r.stdout
print("packaged workflow passed: clean reconcile, owner/removal holds, CSV, invalid input, wrong release, empty inventory, repeat")
