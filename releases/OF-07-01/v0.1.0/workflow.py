import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);a=p/"a";s=p/"s";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x))
 head=dict(gateway="demo",revision="rollout-4")
 put(a,dict(head,schema="nullify.waf.approval/v1",max_age=30,required=[dict(service="service-a",owner="ops",policy_revision="rule-v3")]))
 pin=hashlib.sha256(a.read_bytes()).hexdigest()
 rec=dict(service="service-a",policy_revision="rule-v3",installed_at="2026-12-15T23:00Z",mode="enforce",allowed_case="pass",blocked_case="block",tested_at="2026-12-15T23:06Z",exception_until=None,exception_approval=None)
 good=dict(head,schema="nullify.waf.snapshot/v1",captured="2026-12-15T23:08Z",observed=[rec])
 def run(o,*opts):
  put(s,o)
  return subprocess.run([sys.executable,"-I",str(root/"filter_handoff.py"),str(a),str(s),"--approval-sha256",pin,"--as-of","2026-12-15T23:14Z",*map(str,opts)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,observed=[dict(rec,mode="monitor",blocked_case="unknown",exception_until="2026-12-15T23:13Z",exception_approval="approved-1")])
 r=run(bad);assert r.returncode==1 and json.loads(r.stdout)["initial"]["results"][0]["findings"]==["enforcement_not_confirmed","blocked_control_not_confirmed"]
 ex=dict(good,observed=[dict(rec,mode="monitor",exception_until="2026-12-15T23:20Z",exception_approval="approved-1")])
 r=run(ex);assert r.returncode==1 and json.loads(r.stdout)["initial"]["results"][0]["monitor_exception_recorded"]
 put(n,dict(good,captured="2026-12-15T23:12Z",observed=[dict(rec,tested_at="2026-12-15T23:11Z")]))
 assert run(bad,"--recheck",n).returncode==0
 put(n,good);assert run(good,"--recheck",n).returncode==2
 assert run(dict(good,gateway="wrong")).returncode==2
 print("Saved enforcement and two outcomes passed; expired and active monitoring exceptions not treated as enforcement; fresh corrected recheck passed; foreign scope/replay refused")
