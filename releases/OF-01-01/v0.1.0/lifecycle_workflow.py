import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x))
with tempfile.TemporaryDirectory() as t:
 root=Path(t); bp=Path("baseline.demo.json").resolve();ob=root/"obs"; newer=root/"newer"; reg=root/"reg"
 b=json.loads(bp.read_bytes());o=json.loads(Path("observation.demo.json").read_bytes())
 event=dict(kind="approve",effective=b["approved_on"],baseline_sha256=pin(bp),custody=b["authority"],reviewer="independent-1")
 records=dict(schema="nullify.baseline.lifecycle/v1",device=b["device"],events=[event])
 write(reg,records);write(ob,o)
 def run(*extra):
  return subprocess.run([sys.executable,"-I","baseline_lifecycle.py",str(reg),str(bp),str(ob),"--register-sha256",pin(reg),"--baseline-sha256",pin(bp),"--as-of","2026-12-16",*map(str,extra)],capture_output=True,text=True)
 assert run().returncode==0
 o["controls"]["secure_boot"]["sha256"]="b"*64;write(ob,o)
 assert run().returncode==1
 o["observed_on"]="2026-12-16";o["controls"]["secure_boot"]["sha256"]=b["controls"]["secure_boot"]["sha256"];write(newer,o)
 assert run("--retest",newer).returncode==1
 o["controls"]["secure_boot"]["recorded_on"]="2026-12-16";write(newer,o)
 r=run("--retest",newer);assert r.returncode==0 and json.loads(r.stdout)["retest_closed"]==["secure_boot"]
 records["events"].append(dict(event,kind="revoke",effective="2026-12-16"));write(reg,records)
 assert run().returncode==2
 records["events"][-1]=dict(event,baseline_sha256="c"*64,effective="2026-12-16");write(reg,records)
 assert run().returncode==2
 print("Lifecycle actual isolated CLI: active approved pin passed; mismatch remained open under stale retest; newer control evidence closed the item; revocation and supersession rejected.")
