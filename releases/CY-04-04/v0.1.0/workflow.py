import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);base=p/"b";s=p/"s";r=p/"r"
 a=dict(grant="g1",subject="person-a",role="opaque-admin",approver="reviewer",start="2026-12-15T19:00Z",expires="2026-12-15T20:00Z")
 b=dict(a,grant="g2")
 policy=dict(schema="nullify.grant.policy/v1",realm="lab",owner="access-review",max_age=60,max_duration=90,approved=[a,b],revoked=[dict(grant="g2",at="2026-12-15T19:35Z")])
 base.write_text(json.dumps(policy));pin=hashlib.sha256(base.read_bytes()).hexdigest()
 def grant(x):return {k:v for k,v in x.items() if k!="approver"}
 good=dict(schema="nullify.grant.snapshot/v1",realm="lab",captured="2026-12-15T19:36Z",active=[grant(a)])
 def run(z,*args):
  s.write_text(json.dumps(z))
  return subprocess.run([sys.executable,"-I",str(root/"grant_window.py"),str(base),str(s),"--policy-sha256",pin,"--as-of","2026-12-15T19:44Z",*map(str,args)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=copy.deepcopy(good);bad["active"].append(dict(grant(b),expires=None))
 q=run(bad);assert q.returncode==1 and json.loads(q.stdout)["initial"]["grants"]==[dict(grant="g2",findings=["standing_grant","revoked_in_policy"])]
 r.write_text(json.dumps(dict(good,captured="2026-12-15T19:43Z")));q=run(bad,"--recheck",r)
 assert q.returncode==0 and json.loads(q.stdout)["no_longer_listed"]==["g2"]
 r.write_text(json.dumps(good));assert run(bad,"--recheck",r).returncode==2
 assert run(dict(good,realm="foreign")).returncode==2
 print("Active approval passed; standing revoked grant held; fresh recheck verified it no longer listed; foreign and replay rejected")
