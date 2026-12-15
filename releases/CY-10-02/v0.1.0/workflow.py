import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def dep(n,v,k):return dict(dependency=n,version=v,sha256=k*64)
rec=dict(sequence=8,image_sha256="a"*64,dependencies=[dep("system-lib","3","b"),dep("runtime","5","c")])
policy=dict(schema="nullify.workload.approval/v1",workload="ledger-worker",environment="staging",owner="workload-team",expires="2026-12-20",max_age=2,floor=8,releases=[rec,dict(rec,sequence=7)])
good=dict(rec,schema="nullify.workload.staging/v1",workload="ledger-worker",environment="staging",captured="2026-12-15")
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"policy";s=p/"staging";b.write_text(json.dumps(policy))
 pin=hashlib.sha256(b.read_bytes()).hexdigest()
 def run(x,pin=pin):
  s.write_text(json.dumps(x))
  return subprocess.run([sys.executable,"-I",str(root/"workload_seal.py"),str(b),str(s),"--policy-sha256",pin,"--as-of","2026-12-15"],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=copy.deepcopy(good);bad.update(sequence=7,captured="2026-12-12",image_sha256="d"*64,dependencies=[dep("runtime","4","c"),dep("stray","1","f")])
 r=run(bad);assert r.returncode==1
 q=json.loads(r.stdout);assert q["issues"]==["stale_inventory","rollback_below_floor","image_digest_mismatch"]
 assert {x["finding"] for x in q["dependency_findings"]}=={"dependency_version_mismatch","missing_dependency","unexpected_dependency"}
 assert run(dict(good,environment="other")).returncode==2
 assert run(good,"0"*64).returncode==2
 assert run(good).returncode==0
 print("Clean workload assessment: staged good passed; stale rollback, wrong image, missing/extra/changed dependencies held; wrong scope and bad pin rejected; refreshed export passed")
