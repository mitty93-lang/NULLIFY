import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"model_decision.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json";d=json.loads(sample.read_text());r=run(sample)
assert r.returncode==0 and json.loads(r.stdout)["models"][0]["ready"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"model.json"
    d["evidence"][0].update(reviewer="product",expires="2026-12-15");d["evidence"].pop()
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [e["findings"] for e in json.loads(r.stdout)["models"][0]["checks"]]==[["nonindependent_review","expired"],["missing"]]
    d["evidence"].append(d["evidence"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: reviewed version ready; sponsor self-review, expiry and missing evidence blocked; duplicate refused")
