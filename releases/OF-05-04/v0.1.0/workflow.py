import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"appeal_docket.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
example=root/"example.json";r=run(example);d=json.loads(example.read_text())
assert r.returncode==0 and [x["state"] for x in json.loads(r.stdout)["cases"]]==["reviewed","pending"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"appeals.json"; d["as_of"]="2026-12-23"; d["cases"][0]["review"].update(actor="agent-1",date="2026-12-13")
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["findings"] for x in json.loads(r.stdout)["cases"]]==[["nonindependent_reviewer","late_review"],["overdue"]]
    d["cases"].append(d["cases"][0])
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: independent review and current appeal accepted; late self-review and overdue appeal flagged; duplicate rejected")
