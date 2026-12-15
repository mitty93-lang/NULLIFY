import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 p=Path(td);b=p/"p";r=p/"r"
 def put(p,x):p.write_text(json.dumps(x));return hashlib.sha256(p.read_bytes()).hexdigest()
 hp=put(b,dict(schema="nullify.tee.policy/v1",deployment="test",expires="2026-12-16T00:00Z",max_age=30,workloads=[dict(workload="job",measurement="a"*64,verifier="approved",minimum_tcb=10,owner="operator")]))
 snap=dict(schema="nullify.tee.receipts/v1",deployment="test",captured="2026-12-15T20:24Z",receipts=[dict(workload="job",measurement="a"*64,verifier="approved",tcb=10,verified_at="2026-12-15T20:23Z",verdict="valid",report_id="one")])
 def run(s,pin=None):
  hr=put(r,s)
  return subprocess.run([sys.executable,"-I",str(root/"enclave_review.py"),str(b),str(r),"--policy-sha256",hp,"--receipts-sha256",pin or hr,"--as-of","2026-12-15T20:26Z"],text=True,capture_output=True)
 assert run(snap).returncode==0
 bad=dict(snap,receipts=[dict(snap["receipts"][0],measurement="b"*64,tcb=8,verifier="other",verified_at="2026-12-15T19:10Z",verdict="unknown")])
 r0=run(bad);assert r0.returncode==1 and json.loads(r0.stdout)["findings"][0]["findings"]==["unapproved_verifier","verifier_did_not_validate","measurement_mismatch","tcb_below_floor","stale_receipt"]
 assert run(dict(snap,receipts=[])).returncode==1
 assert run(dict(snap,deployment="other")).returncode==2 and run(snap,"0"*64).returncode==2
 assert run(dict(snap,captured="2026-12-15T20:26Z",receipts=[dict(snap["receipts"][0],report_id="two",verified_at="2026-12-15T20:25Z")])).returncode==0
 print("Pinned validated receipt passed; verifier/measurement/TCB/age deviations held; absent held; foreign/bad pin rejected; refreshed evidence passed")
