import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";r=p/"r";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x))
 put(b,dict(schema="nullify.defender.baseline/v1",host="test",owner="protection",engine_floor="1.10.0.0",signature_floor="1.20.0.0",max_capture_hours=3,max_signature_hours=24,max_scan_hours=72))
 good=dict(schema="nullify.defender.snapshot/v1",host="test",capture="good",recorded="2026-12-15T19:50Z",AMEngineVersion="1.11.0.0",AntivirusSignatureVersion="1.20.0.0",AntivirusSignatureLastUpdated="2026-12-15T18:00Z",QuickScanEndTime="2026-12-15T17:00Z")
 def run(x,*a):
  put(r,x);return subprocess.run([sys.executable,"-I",str(root/"signature_readiness.py"),str(b),str(r),"--sha256",hashlib.sha256(b.read_bytes()).hexdigest(),"--as-of","2026-12-15T19:56Z",*map(str,a)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,capture="bad",recorded="2026-12-15T19:40Z",AMEngineVersion="1.9.0.0",AntivirusSignatureLastUpdated="2026-12-13T18:00Z",QuickScanEndTime=None)
 q=run(bad);assert q.returncode==1 and json.loads(q.stdout)["initial"]["findings"]==["engine_version_below_floor","signature_update_stale","quick_scan_missing"]
 put(n,good);q=run(bad,"--recheck",n);assert q.returncode==0 and len(json.loads(q.stdout)["resolved"])==3
 assert run(dict(good,host="foreign")).returncode==2
 assert run(good,"--recheck",n).returncode==2
 print("Numeric engine/signature floor and current scan passed; stale signatures/obsolete engine/missing scan withheld; fresh recheck resolved 3; foreign/replay rejected")
