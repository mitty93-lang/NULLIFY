import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s"
 def put(p,x):p.write_text(json.dumps(x));return hashlib.sha256(p.read_bytes()).hexdigest()
 standard=dict(tool="defensive-tool",channel="stable",min_version="1.2.0",before_version="2.0.0",supported_through="2027-03-01",owner="support",commitment="contract-a")
 next_line=dict(standard,min_version="2.0.0",before_version="3.0.0",supported_through="2026-12-20",commitment="contract-b")
 policy=dict(schema="nullify.support.plan/v1",portfolio="approved",action_horizon=7,support=[standard,next_line])
 def instance(version,channel="stable"):return dict(asset="lab-asset",tool="defensive-tool",channel=channel,version=version)
 good=dict(schema="nullify.support.installed/v1",portfolio="approved",installed=[instance("1.10.0")])
 def run(x,plan=policy):
  pin=put(b,plan);put(s,x)
  return subprocess.run([sys.executable,"-I",str(root/"support_horizon.py"),str(b),str(s),"--sha256",pin,"--as-of","2026-12-16"],capture_output=True,text=True)
 assert run(good).returncode==0
 r=run(dict(good,installed=[instance("2.0.0")]));q=json.loads(r.stdout)["results"][0]
 assert r.returncode==1 and q["remaining_days"]==4 and q["status"]=="renewal_review" and q["commitment"]=="contract-b"
 r=run(dict(good,installed=[instance("1.10.0","unsupported")]))
 assert r.returncode==1 and json.loads(r.stdout)["results"][0]["status"]=="no_support_range"
 assert run(good,dict(policy,support=[standard,dict(next_line,min_version="1.9.0")])).returncode==2
 assert run(dict(good,portfolio="wrong")).returncode==2 and run(good).returncode==0
 print("Numeric support ranges and release boundary verified; near-expiry and unknown channel held; overlaps/foreign scope rejected; corrected inventory passed")
