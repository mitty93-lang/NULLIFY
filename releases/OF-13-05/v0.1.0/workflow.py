import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 q=Path(d);b=q/"policy";s=q/"snapshot";n=q/"new"
 head=dict(device="workstation-a",profile="baseline",revision="r2")
 policy=dict(head,schema="nullify.config.policy/v1",max_age=2,requirements=[dict(control="boot-protection",desired=True,priority="critical",owner="platform"),dict(control="audit-retention",desired="thirty-days",priority="normal",owner="audit")],exceptions=[dict(control="audit-retention",value="fourteen-days",approver="security",expires="2026-12-16")])
 b.write_text(json.dumps(policy));pin=hashlib.sha256(b.read_bytes()).hexdigest()
 good=dict(head,schema="nullify.config.snapshot/v1",captured="2026-12-14",observations=[dict(control="boot-protection",effective=True,source="approved"),dict(control="audit-retention",effective="fourteen-days",source="approved")])
 def run(x,*a,t="2026-12-15"):
  s.write_text(json.dumps(x))
  return subprocess.run([sys.executable,"-I",str(root/"config_recheck.py"),str(b),str(s),"--policy-sha256",pin,"--as-of",t,*map(str,a)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,observations=good["observations"][1:])
 r=run(bad,t="2026-12-16"); assert r.returncode==1 and [x["status"] for x in json.loads(r.stdout)["initial"]["results"]]==["missing_evidence","expired_exception"]
 new=dict(good,captured="2026-12-16",observations=[good["observations"][0],dict(good["observations"][1],effective="thirty-days")]);n.write_text(json.dumps(new))
 r=run(bad,"--recheck",n,t="2026-12-16");assert r.returncode==0 and len(json.loads(r.stdout)["remediated"])==2
 assert run(dict(good,device="foreign")).returncode==2
 n.write_text(json.dumps(good));assert run(bad,"--recheck",n).returncode==2
 print("Approved baseline and exact temporary exception passed; missing evidence and expired exception held; newer corrected controls passed; foreign and replay rejected")
