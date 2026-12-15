import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"loss_evidence.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
s=root/"example.json";d=json.loads(s.read_text());r=run(s)
assert r.returncode==0 and json.loads(r.stdout)["supported_minor"]==256000
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"loss.json";d["receipts"][1].update(receipt="I-101",minor=71000)
    p.write_text(json.dumps(d));r=run(p);q=json.loads(r.stdout)
    assert r.returncode==1 and q["supported_minor"]==0 and [x["findings"] for x in q["lines"]]==[["reused_receipts"],["reused_receipts","under_documented"]]
    d["receipts"][1]["line"]="unknown";p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: 256000 minor units supported; shared receipts and shortfall withheld; unknown line rejected")
