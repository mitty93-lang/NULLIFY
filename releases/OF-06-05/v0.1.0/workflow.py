import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 p=Path(td);b=p/"b";s=p/"s";n=p/"n"
 def put(p,d):p.write_text(json.dumps(d))
 scope=dict(tenant="demo-collab",revision="r5")
 baseline=dict(scope,schema="nullify.sharing.approval/v1",maximum_default="members",workspaces=[dict(workspace="case-a",owner="ops",maximum_mode="members")],exceptions=[dict(workspace="case-a",approval="change-4",approver="review",allowed_mode="named_guests",expires="2026-12-16")])
 put(b,baseline);pin=hashlib.sha256(b.read_bytes()).hexdigest()
 good=dict(scope,schema="nullify.sharing.snapshot/v1",default_mode="members",captured="2026-12-14",workspaces=[dict(workspace="case-a",effective_mode="named_guests",inherited=False)])
 def run(e,*a,t="2026-12-15"):
  put(s,e)
  return subprocess.run([sys.executable,"-I",str(root/"sharing_review.py"),str(b),str(s),"--sha256",pin,"--as-of",t,*map(str,a)],text=True,capture_output=True)
 r=run(good);assert r.returncode==0 and json.loads(r.stdout)["initial"]["results"][0]["approved_exception"]=="change-4"
 bad=copy.deepcopy(good);bad.update(default_mode="public_link");bad["workspaces"][0]["inherited"]=True
 r=run(bad,t="2026-12-16");q=json.loads(r.stdout)["initial"]
 assert r.returncode==1 and q["default_findings"]==["tenant_default_exceeds_ceiling"] and q["results"][0]["findings"]==["inheritance_evidence_conflict","exception_expired"]
 current=dict(good,captured="2026-12-16",workspaces=[dict(workspace="case-a",effective_mode="members",inherited=True)])
 put(n,current);assert run(bad,"--recheck",n,t="2026-12-16").returncode==0
 put(n,good);assert run(good,"--recheck",n).returncode==2
 assert run(dict(good,tenant="foreign")).returncode==2
 print("Temporary named access exact-match passed; public default, false inheritance, and expired exception held; newer remediated export passed; foreign and replay rejected")
