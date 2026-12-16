import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x))
 scope=dict(realm="approved",revision="r5")
 cutoff="2026-12-16T00:00Z"
 put(b,dict(scope,schema="nullify.identity.containment/v1",max_age=30,cases=[dict(case="case-d",responsible="identity-support",expected_cutoff=cutoff,required_sources=["desk","service"])]))
 pin=hashlib.sha256(b.read_bytes()).hexdigest()
 v=dict(case="case-d",cutoff=cutoff,evaluated_at="2026-12-16T00:10Z",sources=["desk","service"],residual_count=0)
 good=dict(scope,schema="nullify.identity.verification/v1",captured="2026-12-16T00:12Z",verifications=[v])
 def run(x,*opts):
  put(s,x)
  return subprocess.run([sys.executable,"-I",str(root/"containment_evidence.py"),str(b),str(s),"--sha256",pin,"--as-of","2026-12-16T00:25Z",*map(str,opts)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,verifications=[dict(v,sources=["desk"],residual_count=1)])
 q=run(bad);assert q.returncode==1 and json.loads(q.stdout)["initial"]["results"][0]["findings"]==["source_coverage_incomplete_or_unexpected","residual_activity_reported"]
 assert run(dict(good,verifications=[])).returncode==1
 put(n,dict(good,captured="2026-12-16T00:20Z",verifications=[dict(v,evaluated_at="2026-12-16T00:19Z")]))
 assert run(bad,"--recheck",n).returncode==0
 put(n,good);assert run(good,"--recheck",n).returncode==2
 assert run(dict(good,realm="wrong")).returncode==2
 print("Complete saved containment coverage and zero residual activity passed; missing coverage/nonzero residual held; newer corrected batch passed; wrong scope and replay rejected")
