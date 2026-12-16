# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(x):
 return subprocess.run([sys.executable,"-I","GrantOrigins.py","baseline.json",str(x)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert json.loads(a.stdout)["accounts"][0]["origins"]["inventory.read"]==["direct","group:staff"]
b=run("held.json");assert b.returncode==1,b.stderr
v,w=json.loads(b.stdout)["accounts"]
assert v["findings"]==["stale_account","excess_permissions"] and v["origins"]["inventory.edit"]==["group:obsolete"]
assert w["findings"]==["missing_baseline","missing_last_use"] and w["excess"] is None
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"wrong";x=json.loads(Path("accepted.json").read_text());x["accounts"][0]["groups"]=["unknown"];p.write_text(json.dumps(x))
 assert run(p).returncode==2
 x["export"]="other";p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five extracted workflow cases passed: origins, exposure holds, unknown membership, wrong export and deterministic recovery")
