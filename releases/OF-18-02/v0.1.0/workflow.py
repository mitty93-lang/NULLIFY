import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);a=p/"a";s=p/"s";r=p/"r"
 def put(p,x):p.write_text(json.dumps(x))
 head=dict(gateway="demo-gateway",revision="policy-r3")
 rows=[dict(team="demo",model="internal-model",**{"class":"public"},decision="allow",logging="metadata"),dict(team="demo",model="internal-model",**{"class":"restricted"},decision="deny",logging="metadata")]
 put(a,dict(head,schema="nullify.gateway.approval/v1",owner="platform",rules=rows))
 pin=hashlib.sha256(a.read_bytes()).hexdigest()
 good=dict(head,schema="nullify.gateway.snapshot/v1",default_action="deny",default_logging="metadata",rules=rows)
 def run(x,*opts):
  put(s,x)
  return subprocess.run([sys.executable,"-I",str(root/"gateway_policy.py"),str(a),str(s),"--sha256",pin,*map(str,opts)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,default_action="allow",default_logging="content",rules=[rows[0],dict(rows[1],decision="allow",logging="content")])
 r0=run(bad);q=json.loads(r0.stdout)["initial"]
 assert r0.returncode==1 and q["defaults"]==["default_allows_unapproved","default_logging_not_metadata_only"] and q["findings"][0]["findings"]==["unexpected_allow","logging_mismatch","content_logging"]
 put(r,good);assert run(bad,"--recheck",r).returncode==0
 assert run(good,"--recheck",r).returncode==2
 assert run(dict(good,revision="foreign")).returncode==2
 print("Exact deny default and approved metadata logging passed; excessive data access and content logging held; corrected policy passed; foreign and replay rejected")
