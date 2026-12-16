# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(path):
 return subprocess.run([sys.executable,"-I","CustodyTimeline.py","baseline.json",str(path)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert json.loads(a.stdout)["items"][0]["verified_stages"]==["sealed","offered","acknowledged"]
b=run("held.json");assert b.returncode==1,b.stderr
assert json.loads(b.stdout)["items"][0]["findings"]==["awaiting_handoff","digest_mismatch","overdue","stage_order"]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"x.json";s=json.loads(Path("accepted.json").read_text())
 s["events"][2]["actor"]="Observer";p.write_text(json.dumps(s))
 c=run(p);assert c.returncode==1 and "wrong_role" in c.stdout
 s["events"].append(s["events"][-1]);p.write_text(json.dumps(s))
 assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five packaged cases passed: valid handoff, checksum hold, wrong recipient, duplicate event, deterministic retest")
