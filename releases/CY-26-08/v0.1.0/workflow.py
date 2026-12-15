import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"p";s=p/"s"
 policy=dict(schema="nullify.exchange.policy/v1",participants=["opaque-a","opaque-b","opaque-c","opaque-d"],week="2026-12-14",threshold=3,categories=["recovery","policy"])
 b.write_text(json.dumps(policy));pin=hashlib.sha256(b.read_bytes()).hexdigest()
 rows=[dict(participant=x,category="recovery",date="2026-12-14") for x in policy["participants"][:3]]
 rows += [dict(rows[0],category="policy")]*4
 snap=dict(schema="nullify.exchange.snapshot/v1",week="2026-12-14",observations=rows)
 def run(snap,pin=pin):
  s.write_text(json.dumps(snap))
  return subprocess.run([sys.executable,"-I",str(root/"exchange_summary.py"),str(b),str(s),"--policy-sha256",pin],text=True,capture_output=True)
 r=run(snap);assert r.returncode==0 and "opaque-" not in r.stdout
 assert json.loads(r.stdout)["categories"]==[dict(category="policy",status="suppressed"),dict(category="recovery",status="shared",participating_organizations=3)]
 assert run(dict(snap,observations=rows+[dict(rows[0],participant="foreign")])).returncode==2
 assert run(dict(snap,observations=rows+[dict(rows[0],url="https://example.invalid/")])).returncode==2
 assert run(dict(snap,observations=rows+[dict(rows[0],date="2026-12-21")])).returncode==2
 assert run(snap,"0"*64).returncode==2
 assert run(dict(snap,observations=rows[::-1])).stdout==r.stdout
 print("Pinned weekly export: three-member count released; repeat contributor did not lift suppression; opaque IDs absent; foreign, extra data, wrong window and pin refused; order invariant")
