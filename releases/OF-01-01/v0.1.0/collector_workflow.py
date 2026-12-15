import datetime,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
def run(*a):return subprocess.run([sys.executable,"-I",*map(str,a)],capture_output=True,text=True)
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def d(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
with tempfile.TemporaryDirectory() as t:
 p=Path(t);guid="-8be4df61-93ca-11d2-aa0d-00e098032b8c"
 (p/("SecureBoot"+guid)).write_bytes(bytes([7,0,0,0,1]))
 (p/("SetupMode"+guid)).write_bytes(bytes([7,0,0,0,0]))
 refs={str(i):f"{i:064x}" for i in (0,2,4,7)}
 (p/"pcr.txt").write_text("sha256:\n"+"\n".join(f" {i}: 0x{x}" for i,x in refs.items()))
 (p/"inventory.json").write_text('{"Devices":[{"DeviceId":"demo","Version":"2"}]}');(p/"firmware.bin").write_bytes(b"demo firmware inert")
 b=json.loads(Path("baseline.demo.json").read_text())
 for k,v in dict(secure_boot=d(dict(secure_boot=1,setup_mode=0)),tpm_pcr=d(refs),firmware_inventory=d({"demo":"2"}),firmware_image=hashlib.sha256(b"demo firmware inert").hexdigest()).items():b["controls"][k]["sha256"]=v
 bp=p/"policy";bp.write_text(json.dumps(b));op=p/"obs"
 def collect():
  r=run("collector.py","--exports",p,"--device",b["device"],"--source","fixture","--recorded-on","2026-12-15")
  op.write_text(r.stdout);return r.returncode
 def assess():return run("firmware_assessment.py",bp,op,"--as-of","2026-12-15","--baseline-sha256",pin(bp))
 assert collect()==0 and assess().returncode==0
 (p/"pcr.txt").unlink();(p/"firmware.bin").write_bytes(b"changed")
 assert collect()==1
 r=assess();assert r.returncode==1 and [x["status"] for x in json.loads(r.stdout)["controls"]]==["mismatch","match","match","missing"]
 print("Saved export to independent pinned assessment: four match; modified image mismatched and absent PCR unavailable.")
