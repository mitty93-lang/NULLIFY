import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(p):
    r=subprocess.run([sys.executable,"-I",str(root/"coverage_clock.py"),str(p)],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"example.json"; d=json.loads(sample.read_text());r=run(sample)
assert r.returncode==0 and json.loads(r.stdout)["promised_minutes"]==600
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"retainer.json";d["drills"][1]["result"]="fail"
    p.write_text(json.dumps(d));r=run(p);q=json.loads(r.stdout)
    assert r.returncode==1 and q["unverified_minutes"]==360 and q["gaps"]==[dict(lane="primary",weekday=0,start=720,end=1080)]
    d["drills"].append(d["drills"][1])
    p.write_text(json.dumps(d));r=run(p)
    assert r.returncode==2 and not r.stdout
print("Packaged workflow: 600 staffed and tested minutes accepted; failed drill exposes 360-minute gap; duplicates rejected")
