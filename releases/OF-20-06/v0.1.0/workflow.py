import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";e=p/"e"
 def put(p,x):p.write_text(json.dumps(x));return hashlib.sha256(p.read_bytes()).hexdigest()
 common=dict(program="deal-demo",revision="r3")
 tasks=[dict(task=x,owner="team-"+x,depends_on=dep,max_age=7) for x,dep in [("inventory",[]),("restore",["inventory"]),("transfer",["restore"])]]
 plan=dict(common,schema="nullify.integration.plan/v1",tasks=tasks)
 reviews=[dict(task=x["task"],reviewer="evidence-team",date="2026-12-15",result="accepted",receipt=x["task"]+"-r") for x in tasks]
 evidence=dict(common,schema="nullify.integration.evidence/v1",reviews=reviews)
 def run(plan,e):
  pin=put(b,plan);put(p/"e",e)
  return subprocess.run([sys.executable,"-I",str(root/"integration_waves.py"),str(b),str(p/"e"),"--sha256",pin,"--as-of","2026-12-15"],capture_output=True,text=True)
 r=run(plan,evidence);assert r.returncode==0 and [x["wave"] for x in json.loads(r.stdout)["tasks"]]==[1,2,3]
 bad=dict(evidence,reviews=[reviews[0],dict(reviews[1],reviewer="team-restore"),reviews[2]])
 r=run(plan,bad);x=json.loads(r.stdout)["tasks"]
 assert r.returncode==1 and x[1]["findings"]==["owner_review_not_independent"] and x[2]["held_prerequisites"]==["restore"]
 cyclic=dict(plan,tasks=[dict(tasks[0],depends_on=["transfer"]),*tasks[1:]])
 assert run(cyclic,evidence).returncode==2 and run(plan,dict(evidence,revision="r2")).returncode==2
 assert run(plan,evidence).returncode==0
 print("Complete integration scopes ordered into three waves; blocked review propagated to dependent task; circular/wrong-revision scope rejected; corrected review released planning gate")
