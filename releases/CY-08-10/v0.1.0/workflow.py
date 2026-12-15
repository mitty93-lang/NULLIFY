import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def put(p,x):p.write_text(json.dumps(x));return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s";report=p/"audit.sarif"
 bpin=put(b,dict(schema="nullify.sarif.policy/v1",build="a"*64,owner="release-review",min_block="warning",max_age=2,tools=["audit"]))
 d0=dict(version="2.1.0",runs=[dict(tool=dict(driver=dict(name="audit")),invocations=[dict(executionSuccessful=True)],results=[])])
 def run(cap,pin=None):
  sp=put(s,cap)
  return subprocess.run([sys.executable,"-I",str(root/"sarif_posture.py"),str(b),str(s),str(p),"--policy-sha256",bpin,"--capture-sha256",pin or sp,"--as-of","2026-12-15"],capture_output=True,text=True)
 cap=dict(schema="nullify.sarif.capture/v1",build="a"*64,captured="2026-12-15",reports={"audit":put(report,d0)})
 assert run(cap).returncode==0
 d0["runs"][0]["invocations"][0]["executionSuccessful"]=False
 item=dict(ruleId="static-control",level="error",partialFingerprints=dict(nullifyFindingId="b"*64),message=dict(text="inert fixture"))
 d0["runs"][0]["results"]=[item,item]
 cap["reports"]["audit"]=put(report,d0)
 r=run(cap);out=json.loads(r.stdout)
 assert r.returncode==1 and out["gaps"]==["failed:audit"] and len(out["blocking"])==1
 assert run(dict(cap,reports={})).returncode==1
 assert run(dict(cap,build="d"*64)).returncode==2 and run(cap,"0"*64).returncode==2
 d0["runs"][0].update(invocations=[dict(executionSuccessful=True)],results=[])
 cap["reports"]["audit"]=put(report,d0)
 assert run(cap).returncode==0
 print("SARIF saved release evidence: clean analyzer passed; failed/missing coverage and deduplicated finding held; foreign build and bad pin rejected; fresh export passed")
