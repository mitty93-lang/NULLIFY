import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"closeout_queue.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json";d=json.loads(sample.read_text());r=run(sample)
assert r.returncode==0 and json.loads(r.stdout)["actionable"]==0
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"queue.json";d["as_of"]="2026-12-21"
    d["checks"][0].update(reviewer="team-a",revision="R6",checked="2026-12-10",passed=False)
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["findings"] for x in json.loads(r.stdout)["tickets"]]==[["self_review","wrong_revision","review_before_change","failed_review"],["open_overdue"]]
    d["checks"].append(d["checks"][0]);p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: valid closure plus current open accepted; invalid review and overdue flagged; duplicate rejected")
