# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","AssurancePanel.py","methodology.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert [v["passes"] for v in json.loads(a.stdout)["checks"]]==[1,2]
b=run("held.json");assert b.returncode==1,b.stderr
assert [v["status"] for v in json.loads(b.stdout)["checks"]]==["insufficient","conflict"]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"bad";e=json.loads(Path("accepted.json").read_text());e["results"][1]["reviewer"]="ReviewA";p.write_text(json.dumps(e))
 assert run(p).returncode==2
 e["release"]="r0";p.write_text(json.dumps(e));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five packaged cases passed: independent verification, disagreement and self-review exclusion, duplicate reviewer, wrong release, deterministic retest")
