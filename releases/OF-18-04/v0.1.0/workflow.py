import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"policy_pulse.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json";d=json.loads(sample.read_text());r=run(sample)
assert r.returncode==0 and not json.loads(r.stdout)["review_needed"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"events.json"
    d["events"].append(dict(event="e3",policy="data-retention",date="2026-12-15",result="exception",handoff=None))
    p.write_text(json.dumps(d));r=run(p);q=json.loads(r.stdout)["policies"][1]
    assert r.returncode==1 and q["over_budget"]==1 and q["handoffs"]==[dict(event="e3",finding="missing_handoff")]
    d["events"].append(d["events"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: within-budget events with correct handoff accepted; excess exception and missing handoff flagged; duplicates rejected")
