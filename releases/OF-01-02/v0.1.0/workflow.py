import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
with tempfile.TemporaryDirectory() as td:
 p=Path(td);d=p/"lab";d.mkdir();base=p/"b";obs=p/"o"
 raw=("sha256:\n  7: 0x"+"a"*64+"\n").encode(); on=bytes([7,0,0,0,1]);off=bytes([7,0,0,0,0])
 guid="8be4df61-93ca-11d2-aa0d-00e098032b8c"
 for n,b in (("baseline-pcr.txt",raw),("observed-pcr.txt",raw),("SecureBoot-"+guid,on),("SetupMode-"+guid,off)):(d/n).write_bytes(b)
 base.write_text(json.dumps(dict(schema="nullify.boot.baseline/v1",rollout="test",expires="2026-12-20",max_age=2,devices={"lab":dict(owner="platform",baseline_pcr_sha256=h(raw))})))
 row=dict(device="lab",captured="2026-12-15",baseline_pcr_sha256=h(raw),observation_pcr_sha256=h(raw),secure_boot_sha256=h(on),setup_mode_sha256=h(off))
 def run(pin=None):
  obs.write_text(json.dumps(dict(schema="nullify.boot.cohort/v1",rollout="test",observations={"lab":row})))
  return subprocess.run([sys.executable,"-I",str(root/"boot_cohort.py"),str(base),str(obs),str(p),"--as-of","2026-12-15","--baseline-sha256",pin or h(base.read_bytes())],capture_output=True,text=True)
 def status(r):return json.loads(r.stdout)["devices"][0]
 assert run().returncode==0
 changed=raw.replace(b"a"*64,b"b"*64);(d/"observed-pcr.txt").write_bytes(changed)
 assert status(run())["status"]=="evidence_digest_mismatch"
 row["observation_pcr_sha256"]=h(changed);(d/("SecureBoot-"+guid)).write_bytes(off);row["secure_boot_sha256"]=h(off)
 r=run();assert r.returncode==1 and status(r)["boot"]=="POLICY_DEVIATION" and status(r)["pcrs"][0]["status"]=="changed"
 row["device"]="foreign";assert status(run())["status"]=="wrong_device"
 assert run("0"*64).returncode==2
 print("Legacy boot/PCR integration: known-good cohort matched, tamper rejected, authorized drift distinguished, wrong device held, bad pin rejected")
