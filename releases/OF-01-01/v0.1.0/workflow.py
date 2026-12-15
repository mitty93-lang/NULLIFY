import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
baseline=root/"baseline.demo.json"
expected=hashlib.sha256(baseline.read_bytes()).hexdigest()
def run(o,pin=expected):
    r=subprocess.run([sys.executable,"-I",str(root/"firmware_assessment.py"),str(baseline),str(o),"--baseline-sha256",pin,"--as-of","2026-12-15"],capture_output=True,text=True)
    assert "Adam Joseph Rivers" in r.stderr
    return r
sample=root/"observation.demo.json";o=json.loads(sample.read_text());r=run(sample)
assert r.returncode==0 and [x["status"] for x in json.loads(r.stdout)["controls"]]==["match"]*4 and "sha256" not in r.stdout
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"drift.json";o["controls"].pop("firmware_image")
    o["controls"]["firmware_inventory"]["recorded_on"]="2026-12-01"
    o["controls"]["secure_boot"]["sha256"]="b"*64
    p.write_text(json.dumps(o));r=run(p)
    assert r.returncode==1 and [x["status"] for x in json.loads(r.stdout)["controls"]]==["missing","stale","mismatch","match"]
    o["device"]="unexpected";p.write_text(json.dumps(o));r=run(p)
    assert r.returncode==1 and {x["status"] for x in json.loads(r.stdout)["controls"]}=={"wrong_device"}
    r=run(p,"0"*64);assert r.returncode==2 and not r.stdout and "pin mismatch" in r.stderr
print("Packaged workflow: four exact checks passed; missing, stale, mismatch and wrong-device separated; bad baseline pin rejected")
