import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(x):
    r=subprocess.run([sys.executable,"-I",str(root/"fleet_evidence.py"),str(x)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
r=run(root/"example.json")
assert r.returncode==0 and json.loads(r.stdout)["counts"]==dict(pass_count=1,excepted_count=1,action_count=0)
d=json.loads((root/"example.json").read_text())
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"fleet.json"
    d["exceptions"][0]["expires_on"]=d["as_of"]
    d["evidence"][0]["checked_on"]="2026-12-07"
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["status"] for x in json.loads(r.stdout)["results"]]==["expired_exception","stale"]
    d["evidence"].append(d["evidence"][0])
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: fresh pass and approved exception; expired exception and stale evidence flagged; duplicate evidence rejected")
