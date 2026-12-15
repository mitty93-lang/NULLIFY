import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"learning_roster.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
p=root/"example.json";d=json.loads(p.read_text());r=run(p);out=json.loads(r.stdout)
assert r.returncode==0 and [out["complete_count"],out["open_count"]]==[1,1]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"class.json";d["as_of"]="2026-12-21";d["receipts"][0]["rev"]="r2"
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["findings"] for x in json.loads(r.stdout)["follow_up"]]==[["overdue_revision"],["overdue"]]
    d["receipts"].append(d["receipts"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: completed and open training accepted, obsolete and missing overdue receipts flagged, duplicate refused")
