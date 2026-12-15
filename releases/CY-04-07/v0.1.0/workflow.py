import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s";n=p/"n"
 rows=[dict(id="group-a",kind="group",enabled=True,references=["svc-a"]),dict(id="svc-a",kind="service",enabled=False,references=[])]
 v=dict(schema="nullify.directory.restore/v1",realm="lab",checkpoint="backup-1",captured="2026-12-15",objects=rows)
 b.write_text(json.dumps(dict(schema="nullify.directory.approval/v1",realm="lab",checkpoint="backup-1",owner="recovery",valid_through="2026-12-24",max_age=2,objects=rows)))
 pin=hashlib.sha256(b.read_bytes()).hexdigest()
 def run(x,*a):
  s.write_text(json.dumps(x))
  return subprocess.run([sys.executable,"-I",str(root/"directory_restore.py"),str(b),str(s),"--baseline-sha256",pin,"--as-of","2026-12-16",*map(str,a)],capture_output=True,text=True)
 assert run(v).returncode==0
 bad=copy.deepcopy(v);bad["objects"][0].update(enabled=False,references=["unresolved"]);bad["objects"].pop()
 r=run(bad);assert r.returncode==1
 assert [x["findings"] for x in json.loads(r.stdout)["initial"]["findings"]]==[["enabled_state_drift","missing_references","unexpected_references","dangling_references"],["missing_object"]]
 n.write_text(json.dumps(dict(v,captured="2026-12-16")));assert run(bad,"--recheck",n).returncode==0
 assert run(dict(v,realm="other")).returncode==2
 n.write_text(json.dumps(v));assert run(bad,"--recheck",n).returncode==2
 print("Known checkpoint replay passed; disabled/missing/dangling rejected for review; correct newer restore passed; foreign/replayed scope refused")
