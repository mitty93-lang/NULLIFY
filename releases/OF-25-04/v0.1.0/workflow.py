import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"plan";s=p/"dec"
 common=dict(advisory="demo",revision="r3")
 plan=dict(common,schema="nullify.sector.plan/v1",code="recovery",embargo_until="2026-12-15T22:55Z",max_age=40,sectors=[dict(sector=k,liaison="liaison-"+k,jurisdiction="scope") for k in ("a","b")])
 b.write_text(json.dumps(plan));pin=hashlib.sha256(b.read_bytes()).hexdigest()
 rows=[dict(sector=k,liaison="liaison-"+k,at="2026-12-15T22:40Z",decision="approve",severity=v,receipt=k+"-r") for k,v in (("a","low"),("b","moderate"))]
 e=dict(common,schema="nullify.sector.decisions/v1",decisions=rows)
 def run(obj,now="2026-12-15T22:55Z"):
  s.write_text(json.dumps(obj));return subprocess.run([sys.executable,"-I",str(root/"advisory_merge.py"),str(b),str(s),"--sha256",pin,"--as-of",now],capture_output=True,text=True)
 r=run(e);assert r.returncode==0 and json.loads(r.stdout)["advisory_candidate"]==dict(type="recovery",severity="moderate",coordinated_sectors=2)
 r=run(e,"2026-12-15T22:54Z");assert r.returncode==1 and "advisory_candidate" not in json.loads(r.stdout)
 bad=copy.deepcopy(e);bad["decisions"][1].update(decision="withdraw",liaison="foreign")
 r=run(bad);q=json.loads(r.stdout)
 assert r.returncode==1 and q["pending"][0]["findings"]==["wrong_liaison","withdraw"] and "advisory_candidate" not in q
 assert run(dict(e,revision="r2")).returncode==2
 assert run(dict(e,decisions=rows+[rows[0]])).returncode==2 and run(e).returncode==0
 print("Coordinated two-sector review cleared at embargo boundary; withdrawn/foreign liaison held without candidate; wrong revision/duplicate rejected; corrected handoff accepted")
