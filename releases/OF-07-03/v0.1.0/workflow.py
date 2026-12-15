import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"browser_wave.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
s=root/"example.json";d=json.loads(s.read_text());r=run(s)
assert r.returncode==0 and [x["status"] for x in json.loads(r.stdout)["devices"]]==["current","excepted","pending"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"wave.json";d["as_of"]="2026-12-23"
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["finding"] for x in json.loads(r.stdout)["devices"] if x["status"]=="action"]==["exception_expired","missing_install"]
    d["inventory"].append(d["inventory"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: current/excepted/pending accepted; expired and overdue absent flagged; duplicate device rejected")
