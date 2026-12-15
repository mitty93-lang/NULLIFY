import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 p=Path(td);k=p/"k";pub=p/"pub";m=p/"m";sig=p/"sig";i=p/"i";later=p/"later"
 def opens(*a):subprocess.run(["openssl",*map(str,a)],check=True,capture_output=True)
 opens("ecparam","-name","prime256v1","-genkey","-noout","-out",k)
 opens("pkey","-in",k,"-pubout","-out",pub)
 def put(file,obj):file.write_text(json.dumps(obj))
 sha=lambda b:hashlib.sha256(b).hexdigest()
 data=dict(schema="nullify.rollout.approvals/v1",campaign="approved-window",fleet="lab",issued="2026-12-10",expires="2026-12-20",max_age_days=3,
 approved=[dict(component="controller",version="v2",sha256=sha(b"benign rollout manifest demo"),owner="platform")])
 put(m,data);opens("dgst","-sha256","-sign",k,"-out",sig,m)
 v=dict(schema="nullify.rollout.inventory/v1",campaign="approved-window",fleet="lab",captured="2026-12-14",staged=[{k:x for k,x in data["approved"][0].items() if k!="owner"}])
 put(i,v)
 def run(*a):return subprocess.run([sys.executable,"-I",str(root/"rollout_trust.py"),*map(str,(m,sig,pub,i)),"--public-key-sha256",sha(pub.read_bytes()),"--as-of","2026-12-15",*map(str,a)],capture_output=True,text=True)
 r=run();assert r.returncode==0 and json.loads(r.stdout)["initial"]["verified_manifest"]
 put(later,dict(v,captured="2026-12-15"))
 v["staged"][0].update(version="v1",sha256=sha(b"wrong benign item"))
 v["staged"].append(dict(component="stray",version="v1",sha256=sha(b"extra")));v["captured"]="2026-12-11";put(i,v)
 r=run();assert r.returncode==1 and json.loads(r.stdout)["initial"]["controls"][0]["findings"]==["stale_snapshot","wrong_version","digest_mismatch"]
 assert run("--recheck",later).returncode==0
 old=sig.read_bytes();sig.write_bytes(b"");assert run().returncode==2
 sig.write_bytes(old);m.write_bytes(m.read_bytes()+b" ");assert run().returncode==2
 print("Exact OpenSSL signed approval passed; stale/wrong/unexpected staging withheld; fresh recheck passed; unsigned/altered approvals rejected")
