import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"procurement_gate.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json";d=json.loads(sample.read_text()); r=run(sample);q=json.loads(r.stdout)
assert r.returncode==0 and q["blocked"]==0 and q["advisory_gaps"]==1
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"bid.json"
    d["supplier"][0]["revision"]="r1";d["acceptance"][0]["submission"]="S-91"
    p.write_text(json.dumps(d));r=run(p);q=json.loads(r.stdout)
    assert r.returncode==1 and q["results"][0]["findings"]==["submission_wrong_bid_revision","review_wrong_submission"]
    d["acceptance"].append(d["acceptance"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: exact mandatory evidence accepted; advisory gap visible; wrong revision and submission blocked; duplicate rejected")
