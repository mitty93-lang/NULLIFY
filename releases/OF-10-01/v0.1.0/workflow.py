import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x))
 scope=dict(estate="demo",revision="r8")
 put(b,dict(scope,schema="nullify.storage.approval/v1",max_age=2,required=[dict(store="archive",owner="storage",group="default")]))
 pin=hashlib.sha256(b.read_bytes()).hexdigest()
 group=dict(group="default",block_public="yes")
 store=dict(store="archive",group="default",block_public="yes",encryption="yes",audit="yes")
 good=dict(scope,schema="nullify.storage.snapshot/v1",captured="2026-12-15",groups=[group],stores=[store])
 def run(x,*a):
  put(s,x)
  return subprocess.run([sys.executable,"-I",str(root/"storage_posture.py"),str(b),str(s),"--sha256",pin,"--as-of","2026-12-16",*map(str,a)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,groups=[dict(group,block_public="no")],stores=[dict(store,audit="unknown")])
 r=run(bad);q=json.loads(r.stdout)["initial"]["findings"][0]
 assert r.returncode==1 and q["priority"]=="high" and q["findings"]==["group_public_block_unconfirmed","audit_unconfirmed"]
 assert run(dict(good,stores=[dict(store,group="unsupplied")])).returncode==2
 put(n,dict(good,captured="2026-12-16"));assert run(bad,"--recheck",n).returncode==0
 put(n,good);assert run(good,"--recheck",n).returncode==2
 print("Cloud snapshot with both layers passed; one permissive layer and unknown audit held, missing scope and replay rejected, fresh corrected export passed")
