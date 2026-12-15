import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"scope";e=p/"e"
 b.write_text(json.dumps(dict(schema="nullify.cloudcase.scope/v1",case="case-a",resources=[dict(resource="cloud-asset",owner="restore-team",max_restore_minutes=30)])))
 pin=hashlib.sha256(b.read_bytes()).hexdigest()
 def event(stage,minute):
  return dict(resource="cloud-asset",stage=stage,at=f"2026-12-15T21:{minute:02}Z",receipt=stage+"-ref")
 complete=[event("impact",0),event("contained",7),event("restored",30),event("validated",35)]
 def run(events,case="case-a"):
  e.write_text(json.dumps(dict(schema="nullify.cloudcase.events/v1",case=case,events=events)))
  return subprocess.run([sys.executable,"-I",str(root/"cloud_recovery.py"),str(b),str(e),"--scope-sha256",pin,"--as-of","2026-12-15T21:55Z"],capture_output=True,text=True)
 r=run(complete[::-1]);assert r.returncode==0 and json.loads(r.stdout)["resources"][0]["min_elapsed"]==30
 r=run(complete[:2]);assert r.returncode==1 and set(json.loads(r.stdout)["resources"][0]["findings"])=={"missing_restored","missing_validated","restore_objective_overdue"}
 r=run([*complete[:2],event("restored",40),event("validated",36)])
 assert r.returncode==1 and json.loads(r.stdout)["resources"][0]["findings"]==["misordered_validated","restore_objective_exceeded"]
 assert run(complete+[complete[0]]).returncode==2 and run(complete,"foreign").returncode==2 and run(complete).returncode==0
 print("Exact 30-minute objective passed in unordered input; incomplete overdue and misordered late milestones held; duplicate/foreign rejected; corrected evidence accepted")
