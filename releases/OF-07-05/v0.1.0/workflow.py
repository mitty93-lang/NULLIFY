import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def invoke(p):
    r=subprocess.run([sys.executable,"-I",str(root/"checkout_scripts.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
p=root/"example.json"; r=invoke(p)
assert r.returncode==0 and json.loads(r.stdout)["counts"]=={"approved_change":1,"match":1}
data=json.loads(p.read_text())
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"batch.json"
    data["as_of"]="2026-12-16"
    data["observed"][1]["slot"]="stray"
    p.write_text(json.dumps(data));r=invoke(p)
    assert r.returncode==1 and json.loads(r.stdout)["counts"]=={"expired_approval":1,"missing":1,"unexpected":1}
    data["observed"].append(data["observed"][0])
    p.write_text(json.dumps(data));r=invoke(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: exact different digest approved; expiry, missing, unexpected flagged; duplicate rejected")
