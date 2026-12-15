import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);base=p/"p";s=p/"s";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x))
 put(base,dict(schema="nullify.openapi.review/v1",api="ledger",owner="appsec",operations={"readLedger":["client"],"publicStatus":[]}))
 pin=hashlib.sha256(base.read_bytes()).hexdigest()
 good={"openapi":"3.1.2","x-nullify-api-id":"ledger","info":{"title":"Demo","version":"0.1"},"components":{"securitySchemes":{"client":{"type":"mutualTLS"},"extra":{"type":"http","scheme":"bearer"}}},"security":[{"client":[]}],"paths":{"/internal-demo":{"get":{"operationId":"readLedger","responses":{"200":{"description":"ok"}}}},"/status":{"get":{"operationId":"publicStatus","security":[],"responses":{"200":{"description":"ok"}}}}}}
 def run(x,*a):
  put(s,x)
  return subprocess.run([sys.executable,"-I",str(root/"api_policy.py"),str(base),str(s),"--policy-sha256",pin,*map(str,a)],text=True,capture_output=True)
 assert run(good).returncode==0
 bad=copy.deepcopy(good);op=bad["paths"]["/internal-demo"]["get"];op["security"]=[{"client":[]},{}]
 r=run(bad);assert r.returncode==1 and json.loads(r.stdout)["initial"]["findings"]==[dict(operation="readLedger",finding="anonymous_alternative")] and "internal-demo" not in r.stdout
 op["security"]=[{"client":[]},{"extra":[]}]
 assert json.loads(run(bad).stdout)["initial"]["findings"][0]["finding"]=="required_scheme_missing_from_alternative"
 put(n,good);assert run(bad,"--recheck",n).returncode==0
 assert run(good,"--recheck",n).returncode==2
 op["security"]=[{"undeclared":[]}]
 assert run(bad).returncode==2
 print("Pinned API policy: inherited mTLS and approved public operation passed, anonymous and weaker OR alternatives flagged, corrected contract passed, identical/undefined evidence refused")
