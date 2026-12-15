import json,subprocess,sys,tempfile
from pathlib import Path
from pathlib import Path as P

root=Path(__file__).resolve().parent
def run(path):
    result=subprocess.run([sys.executable,"-I",str(root/"parser_continuity.py"),str(path)],text=True,capture_output=True,check=False)
    assert "Adam Joseph Rivers" in result.stderr
    return result
good=run(root/"example.json")
assert good.returncode==0 and len(json.loads(good.stdout)["healthy"])==2
with tempfile.TemporaryDirectory() as d:
    data=json.loads((root/"example.json").read_text())
    data["receipt"].pop()
    data["receipt"][0].update(parsed=400,revision="rules.6")
    bad=P(d)/"degraded.json"
    bad.write_text(json.dumps(data))
    result=run(bad)
    assert result.returncode==1 and json.loads(result.stdout)["findings"]==[{"source":"archive-gateway","findings":["revision_mismatch","parser_failures"]},{"source":"office-audit","findings":["missing_receipt"]}]
    data["receipt"][0]["observed_at"]="2026-12-15T11:00:01Z"
    bad.write_text(json.dumps(data))
    result=run(bad)
    assert result.returncode==2 and not result.stdout
print("Packaged workflow: 2 healthy sources; wrong revision with parse failures and missing receipt rejected; future receipt rejected")
