import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"mitigation_receipt.py"),str(p)],text=True,capture_output=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
s=root/"example.json";d=json.loads(s.read_text());r=run(s)
assert r.returncode==0 and not json.loads(r.stdout)["review_needed"]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"review.json";d["as_of"]="2026-12-15T12:35Z"
    d["cases"][0].update(acknowledged="2026-12-15T11:11Z",team="other")
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==1 and [x["findings"] for x in json.loads(r.stdout)["cases"]]==[["acknowledgment_late","incorrect_or_missing_team"],["acknowledgment_overdue","mitigation_overdue"]]
    d["cases"][0]["mitigated"]="2026-12-15T11:06Z";p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: timely and pending accepted; late/wrong and overdue milestones flagged; inverted chronology rejected")
