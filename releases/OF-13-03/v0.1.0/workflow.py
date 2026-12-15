import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"owner_concord.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json";d=json.loads(sample.read_text());r=run(sample)
assert r.returncode==0 and json.loads(r.stdout)["matched_count"]==2
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"snapshot.json"
    d["sources"][1]["assets"].pop()
    d["sources"][1]["assets"][0]["owner"]="team-z"
    d["sources"][1]["assets"].append(dict(id="unit-1",owner=None))
    p.write_text(json.dumps(d));r=run(p);findings=json.loads(r.stdout)["findings"]
    assert r.returncode==1 and findings[0]==dict(id="unit-1",missing_sources=[],duplicate_sources=["custody"],blank_owner_sources=["custody"],conflicting_owners=["team-a","team-z"]) and findings[1]["missing_sources"]==["custody"]
    d["sources"].append(d["sources"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: 2 matched assets; conflicting, duplicate, blank and missing evidence flagged; duplicate source rejected")
