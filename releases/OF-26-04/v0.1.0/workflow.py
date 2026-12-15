import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";x=p/"x";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x));return hashlib.sha256(p.read_bytes()).hexdigest()
 common=dict(product="demo",approval="r1")
 required=[dict(model="board",channel=k,revision="v3",owner="support",minimum_remaining_days=30,recovery_max_age=30) for k in ("standard","extended")]
 pin=put(b,dict(common,schema="nullify.oem.plan/v1",required=required))
 obs=[dict(model=r["model"],channel=r["channel"],revision=r["revision"],owner=r["owner"],supported_through="2027-01-14",recovery_tested="2026-12-01",recovery_pass=True,receipt=r["channel"]+"-receipt") for r in required]
 good=dict(common,schema="nullify.oem.handoff/v1",observed=obs)
 def run(v,*opts):
  put(x,v)
  return subprocess.run([sys.executable,"-I",str(root/"oem_lifecycle.py"),str(b),str(x),"--plan-sha256",pin,"--as-of","2026-12-15",*map(str,opts)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,observed=[dict(obs[0],revision="v2",supported_through="2027-01-01",recovery_tested="2026-10-10",recovery_pass=False)])
 rr=run(bad);o=json.loads(rr.stdout)["initial"]["results"]
 assert rr.returncode==1 and o[0]["findings"]==["missing_handoff"] and o[1]["findings"]==["wrong_revision","support_window_too_short","stale_recovery_evidence","failed_recovery_evidence"]
 put(n,good);assert run(bad,"--recheck",n).returncode==0
 assert run(good,"--recheck",n).returncode==2 and run(dict(good,product="other")).returncode==2
 print("Exact support-window boundary and recovery receipts passed; missing/wrong/short/stale/failed handoffs held; corrected evidence passed; foreign and replay refused")
