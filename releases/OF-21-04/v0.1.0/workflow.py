import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"drill_scorecard.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
s=root/"example.json";d=json.loads(s.read_text());r=run(s)
assert r.returncode==0 and json.loads(r.stdout)["participants"][0]["status"]=="ready"
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"practice.json"
    d["assessments"][0]["passed"]=False;d["participants"].append(dict(id="p02",role="coordinator"))
    p.write_text(json.dumps(d));r=run(p);q=json.loads(r.stdout)["participants"]
    assert r.returncode==1 and [x["status"] for x in q]==["needs_coaching","incomplete"] and q[0]["mandatory_failures"]==["handoff"]
    d["assessments"].append(d["assessments"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: clean tabletop pass; mandatory failure plus unobserved participant flagged; duplicate rejected")
