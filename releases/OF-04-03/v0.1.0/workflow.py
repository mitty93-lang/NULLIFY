import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d); b=p/"b";s=p/"s";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x))
 scope=dict(realm="test-realm",batch="batch-6")
 def transition(k,a,prior,new):return dict(subject=k,action=a,owner="identity-ops",effective="2026-12-14",due="2026-12-15",approved_roles=new,prior_roles=prior)
 put(b,dict(scope,schema="nullify.lifecycle.batch/v1",requirements=[transition("a","join",[],["approved-a"]),transition("b","move",["old-b"],["new-b"]),transition("c","leave",["removed-c"],[])]))
 pin=hashlib.sha256(b.read_bytes()).hexdigest()
 def state(k,enabled,roles):return dict(subject=k,enabled=enabled,observed_roles=roles)
 good=dict(scope,schema="nullify.lifecycle.snapshot/v1",captured="2026-12-15",observations=[state("a",True,["approved-a"]),state("b",True,["new-b"]),state("c",False,[])])
 def run(o,*opts):
  put(s,o);return subprocess.run([sys.executable,"-I",str(root/"identity_transitions.py"),str(b),str(s),"--sha256",pin,"--as-of","2026-12-16",*map(str,opts)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,observations=[good["observations"][0],state("b",True,["old-b","new-b"]),state("c",True,["removed-c"])])
 r=run(bad);q=json.loads(r.stdout)["initial"]["rows"]
 assert r.returncode==1 and q[1]["findings"]==["unapproved_memberships","prior_roles_remaining"] and q[2]["findings"]==["leaver_still_enabled","leaver_memberships_remaining"]
 put(n,dict(good,captured="2026-12-16"));assert run(bad,"--recheck",n).returncode==0
 assert run(dict(good,batch="wrong")).returncode==2
 put(n,good);assert run(good,"--recheck",n).returncode==2
 print("Join/move/leave approved controls passed; prior access and enabled leaver held; verified newer correction passed; wrong scope/replay rejected")
