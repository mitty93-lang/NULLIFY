import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"custody_approval.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
s=root/"example.json";d=json.loads(s.read_text());r=run(s)
assert r.returncode==0 and json.loads(r.stdout)["results"][0]["claimed_approvals"]==2
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"drill.json";d["drills"][0]["policy"]="p2"
    votes=d["drills"][0]["votes"];votes[1].update(actor="lead",approved=False)
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and json.loads(r.stdout)["results"][0]["findings"]==["wrong_policy","coordinator_self_approval:observer","wrong_actor_role:observer","declined:observer"]
    votes.append(votes[1]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: exact and independent approvals passed; obsolete revision and self-approval flagged; duplicate refused")
