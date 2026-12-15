import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"b";s=p/"s";notices=p/"notices"; notices.mkdir()
 pristine=b"Demonstration component attribution.\n"
 (notices/"NOTICE-DEMO").write_bytes(pristine)
 digest=lambda x:hashlib.sha256(x).hexdigest()
 def put(p,x):p.write_text(json.dumps(x))
 scope=dict(product="embedded-demo",channel="integration",revision="r3")
 put(b,dict(scope,schema="nullify.oem.rights/v1",approvals=[dict(component="demo",version="v1",license="MIT",approval="rights-ref",notices={"NOTICE-DEMO":digest(pristine)})]))
 pin=digest(b.read_bytes())
 good=dict(scope,schema="nullify.oem.contents/v1",entries=[dict(component="demo",version="v1",license="MIT")])
 def run(v):
  put(s,v)
  return subprocess.run([sys.executable,"-I",str(root/"notice_gate.py"),str(b),str(s),str(notices),"--sha256",pin],capture_output=True,text=True)
 assert run(good).returncode==0
 (notices/"NOTICE-DEMO").write_bytes(b"changed")
 r=run(dict(good,entries=[dict(component="demo",version="v2",license="Apache-2.0")]))
 q=json.loads(r.stdout);assert r.returncode==1 and q["notices"][0]["finding"]=="bytes_mismatch" and q["components"][0]["findings"]==["wrong_component_version","declared_license_mismatch"]
 (notices/"NOTICE-DEMO").unlink();assert json.loads(run(good).stdout)["notices"][0]["finding"]=="missing"
 (notices/"NOTICE-DEMO").symlink_to(b);assert run(good).returncode==2
 (notices/"NOTICE-DEMO").unlink();(notices/"NOTICE-DEMO").write_bytes(pristine)
 assert run(good).returncode==0 and run(dict(good,channel="foreign")).returncode==2
 print("Pinned OEM notice bytes and declarations passed; missing/altered notices and version/license drift held; symlink and foreign scope rejected; restored bytes passed")
