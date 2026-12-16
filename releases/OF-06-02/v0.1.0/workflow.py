# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(p):
 return subprocess.run([sys.executable,"-I","MailCleanup.py","approved.json",str(p)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert json.loads(a.stdout)["rows"][0]["last_state"]=="verified_absent"
b=run("held.json");assert b.returncode==1,b.stderr
q=json.loads(b.stdout);assert q["rows"][0]["last_state"]=="restored" and q["unexpected"][0]["mailbox"]=="OUTSIDE"
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"new";x=json.loads(Path("accepted.json").read_text());e=x["events"]
 x["events"]=e[-1:];p.write_text(json.dumps(x))
 c=run(p);assert c.returncode==1 and "verification_without_applied_action" in c.stdout
 e[-1]["time"]=e[-2]["time"];x["events"]=e;p.write_text(json.dumps(x));assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five packaged workflow cases passed: verified cleanup, restored and outside scope hold, no applied action, timestamp ambiguity, deterministic retest")
