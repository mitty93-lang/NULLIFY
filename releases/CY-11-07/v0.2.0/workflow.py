import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from datetime import datetime,timezone,timedelta
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 def opens(*a):subprocess.run(["openssl",*map(str,a)],cwd=p,check=True,capture_output=True)
 def ca(prefix):
  opens("req","-new","-x509","-newkey","ec","-pkeyopt","ec_paramgen_curve:P-256","-nodes","-days","90","-subj","/CN="+prefix,"-addext","basicConstraints=critical,CA:TRUE","-addext","keyUsage=critical,keyCertSign,cRLSign","-keyout",prefix+".key","-out",prefix+".pem")
 ca("good");ca("other")
 opens("req","-new","-newkey","ec","-pkeyopt","ec_paramgen_curve:P-256","-nodes","-subj","/CN=web.example.invalid","-keyout","test.key","-out","test.csr")
 (p/"ext").write_text("basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:web.example.invalid\nauthorityKeyIdentifier=keyid,issuer\n")
 opens("x509","-req","-in","test.csr","-CA","good.pem","-CAkey","good.key","-CAcreateserial","-days","5","-extfile","ext","-out","leaf.pem")
 now=(datetime.now(timezone.utc)+timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 def run(ca,dns,horizon,pin=None):
  source=p/(ca+".pem");return subprocess.run([sys.executable,"-I",str(root/"chain_horizon.py"),str(source),str(p/"leaf.pem"),"--trust-sha256",pin or hashlib.sha256(source.read_bytes()).hexdigest(),"--dns",dns,"--as-of",now,"--horizon-days",str(horizon)],capture_output=True,text=True)
 assert run("good","web.example.invalid",3).returncode==0
 r=run("good","web.example.invalid",7);assert r.returncode==1 and "expired" in json.loads(r.stdout)["horizon_findings"]
 r=run("good","wrong.example.invalid",3);assert r.returncode==1 and "wrong_dns_identity" in json.loads(r.stdout)["current_findings"]
 r=run("other","web.example.invalid",3);assert r.returncode==1 and json.loads(r.stdout)["current"]=="fail"
 assert run("good","web.example.invalid",3,"0"*64).returncode==2
 print("Native OpenSSL TLS chain: valid pinned CA/DNS passed; unrelated CA, wrong DNS and horizon expiry rejected; external pin mismatch blocked")
