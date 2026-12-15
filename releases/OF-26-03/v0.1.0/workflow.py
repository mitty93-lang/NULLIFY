import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s"
 common=dict(benchmark="defensive-control",baseline="prior",candidate="next")
 policy=dict(common,schema="nullify.benchmark.policy/v1",alpha_ppm=50000,cohorts=[dict(cohort="essential",floor_percent=50,minimum_cases=12)],cases=[dict(case=f"c{i}",cohort="essential") for i in range(12)])
 b.write_text(json.dumps(policy));pin=hashlib.sha256(b.read_bytes()).hexdigest()
 good=dict(common,schema="nullify.benchmark.results/v1",results=[dict(case=f"c{i}",baseline_pass=True,candidate_pass=True) for i in range(12)])
 def run(obj):
  s.write_text(json.dumps(obj))
  return subprocess.run([sys.executable,"-I",str(root/"paired_benchmark.py"),str(b),str(s),"--sha256",pin],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,results=[dict(r,candidate_pass=i>=6) for i,r in enumerate(good["results"])])
 r=run(bad);q=json.loads(r.stdout)["cohorts"][0]
 assert r.returncode==1 and q["findings"]==["paired_regression_signal"] and q["one_sided_p"]==1/64
 q=json.loads(run(dict(bad,results=bad["results"][:-1])).stdout)["cohorts"][0]
 assert "missing_cases" in q["findings"] and "paired_regression_signal" not in q["findings"]
 assert run(dict(good,candidate="wrong")).returncode==2 and run(good).returncode==0
 print("Pinned matched-set comparison passed; six regressed pairs flagged even at 50% floor; partial cohort blocked but not inferred; incompatible build rejected; refreshed result passed")
