import json,sys,subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def call(p):
    r=subprocess.run([sys.executable,"-I",str(root/"service_terms.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json"; r=call(sample)
assert r.returncode==0 and [x["recorded_outage_minutes"] for x in json.loads(r.stdout)["services"]]==[75,0]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"shift.json"; d=json.loads(sample.read_text())
    d["plans"][0]["monthly_budget_minutes"]=60
    d["coverage"].pop()
    p.write_text(json.dumps(d));r=call(p)
    assert r.returncode==1 and [x["findings"] for x in json.loads(r.stdout)["services"]]==[["allowance_exceeded"],["incomplete_observation"]]
    d["outages"][0]["service"]="unknown"
    p.write_text(json.dumps(d));r=call(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: overlapping minutes merged; poor SLA and missing coverage flagged; unknown service rejected")
