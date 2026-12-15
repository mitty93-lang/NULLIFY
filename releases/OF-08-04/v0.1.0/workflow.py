import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"signoff_matrix.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
p=root/"example.json"; d=json.loads(p.read_text());r=run(p)
assert r.returncode==0 and [x["status"] for x in json.loads(r.stdout)["gates"]]==["waived","pass"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"build.json"
    d["receipts"][0]["artifact"]="b"*64; d["waivers"][0]["dates_from"]="2026-12-16"
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["status"] for x in json.loads(r.stdout)["gates"]]==["waiver_not_effective","wrong_artifact"]
    d["receipts"].append(d["receipts"][0])
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: exact pass and current independent waiver accepted; future waiver and wrong build blocked; duplicate rejected")
