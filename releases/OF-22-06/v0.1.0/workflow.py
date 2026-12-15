import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"update_window.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
s=root/"example.json";d=json.loads(s.read_text());r=run(s)
assert r.returncode==0 and [x["state"] for x in json.loads(r.stdout)["results"]]==["received","open"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"shift.json"; d["as_of"]="2026-12-15T13:01Z"
    d["updates"][0].update(revision="r3",at="2026-12-15T10:01Z")
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["findings"] for x in json.loads(r.stdout)["results"]]==[["late_update","wrong_revision"],["missed_update"]]
    d["windows"].append(d["windows"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: approved exact revision and open window accepted; late, wrong-revision and missed update flagged; duplicate rejected")
