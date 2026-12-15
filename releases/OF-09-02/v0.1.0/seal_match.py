# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Require an exact digest and trusted-key detached signature before release use."""
import argparse,hashlib,hmac,json,os,re,shutil,subprocess,sys,tempfile
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def read(p,n):
    if not p.is_file():raise ValueError("input must be a regular file")
    with p.open("rb") as f:b=f.read(n+1)
    if not b or len(b)>n:raise ValueError("file empty or too large")
    return b
def public_key(data):
    if not re.fullmatch(rb"-----BEGIN PUBLIC KEY-----\r?\n(?:[A-Za-z0-9+/=]+\r?\n)+-----END PUBLIC KEY-----[ \t\r\n]*",data):
        raise ValueError("public PEM key only")
def verify(artifact,signature,key,digest):
    if not re.fullmatch(r"[0-9a-fA-F]{64}",digest):raise ValueError("expected SHA-256 hex")
    public_key(key)
    actual=hashlib.sha256(artifact).hexdigest()
    if not hmac.compare_digest(actual,digest.lower()):
        return {"sha256":actual,"status":"digest_mismatch"}
    exe=shutil.which("openssl")
    if not exe:raise ValueError("OpenSSL unavailable")
    env={"PATH":os.environ["PATH"],"LC_ALL":"C","OPENSSL_CONF":os.devnull}
    with tempfile.TemporaryDirectory() as d:
        p,q=[Path(d)/v for v in ("public.pem","signature")]
        p.write_bytes(key);q.write_bytes(signature)
        valid=subprocess.run([exe,"pkey","-pubin","-in",str(p),"-noout"],capture_output=True,env=env,timeout=10)
        if valid.returncode:raise ValueError("cannot parse approved public key")
        result=subprocess.run([exe,"dgst","-sha256","-verify",str(p),"-signature",str(q)],input=artifact,capture_output=True,env=env,timeout=10)
        return {"sha256":actual,"status":"verified" if result.returncode==0 else "signature_not_verified"}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    for n in ("artifact","signature","public_key"):p.add_argument(n,type=Path)
    p.add_argument("expected_sha256")
    a=p.parse_args();print("Created by "+CREDIT,file=sys.stderr)
    try:
        o=verify(read(a.artifact,32*1024*1024),read(a.signature,16384),read(a.public_key,65536),a.expected_sha256)
        print(json.dumps(o,indent=2));return int(o["status"]!="verified")
    except (ValueError,OSError,KeyError,subprocess.TimeoutExpired) as e:print("SealMatch: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
