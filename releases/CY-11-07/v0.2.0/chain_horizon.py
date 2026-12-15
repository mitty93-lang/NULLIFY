# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Validate saved TLS server certificate chains against a pinned local trust bundle."""
import argparse,hashlib,hmac,json,re,subprocess,sys,tempfile
from datetime import datetime,timezone,timedelta
from pathlib import Path
def read(p,n=1048576):
    with p.open("rb") as f:b=f.read(n+1)
    if len(b)>n:raise ValueError("input exceeds limit")
    return b
def pem(b,one=False):
    records=re.findall(rb"-----BEGIN CERTIFICATE-----[\r\nA-Za-z0-9+/=]+-----END CERTIFICATE-----",b)
    if not records or b.strip()!=b"\n".join(records) and re.sub(rb"\s",b"",b)!=re.sub(rb"\s",b"",b"".join(records)):
        raise ValueError("expected only PEM certificates")
    if one and len(records)!=1:raise ValueError("expected exactly one leaf")
def call(args):
    return subprocess.run(["openssl",*args],capture_output=True,text=True,timeout=10)
def diagnose(result):
    # OpenSSL verification errors are matched only for selected stable numeric identifiers.
    known={9:"not_yet_valid",10:"expired",18:"untrusted_self_signed",19:"untrusted_self_signed_chain",20:"issuer_unavailable",21:"unable_to_verify",24:"invalid_ca",26:"wrong_purpose",62:"wrong_dns_identity"}
    errs=[]
    for n in re.findall(r"(?m)^error (\d+) at ",result.stderr):
        label=known.get(int(n),"verification_error_"+n)
        if label not in errs:errs.append(label)
    return errs or ["verification_failed"]
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("roots",type=Path);ap.add_argument("leaf",type=Path)
    ap.add_argument("--intermediates",type=Path);ap.add_argument("--trust-sha256",required=True);ap.add_argument("--dns",required=True);ap.add_argument("--as-of",required=True);ap.add_argument("--horizon-days",type=int,default=30);a=ap.parse_args()
    try:
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?",a.dns) or any(not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?",l) for l in a.dns.split(".")):raise ValueError("invalid expected DNS name")
        if not 0<=a.horizon_days<=365 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",a.as_of):raise ValueError("invalid requested UTC date or horizon")
        start=datetime.fromisoformat(a.as_of[:-1]+"+00:00")
        if start.year<1970:raise ValueError("date must be 1970 or later")
        roots=read(a.roots);leaf=read(a.leaf);inter=read(a.intermediates) if a.intermediates else None
        if not re.fullmatch(r"[a-f0-9]{64}",a.trust_sha256) or not hmac.compare_digest(a.trust_sha256,hashlib.sha256(roots).hexdigest()):raise ValueError("trust PEM pin mismatch")
        pem(roots);pem(leaf,True)
        if inter is not None:pem(inter)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for name,b in (("ca.pem",roots),("leaf.pem",leaf),("inter.pem",inter)):
                if b is not None:(p/name).write_bytes(b)
            base=["verify","-no-CAfile","-no-CApath","-no-CAstore","-trusted",str(p/"ca.pem"),"-purpose","sslserver","-verify_hostname",a.dns,"-x509_strict"]
            if inter is not None:base.extend(["-untrusted",str(p/"inter.pem")])
            def verify(t):return call([*base,"-attime",str(int(t.timestamp())),str(p/"leaf.pem")])
            now=verify(start); future=verify(start+timedelta(days=a.horizon_days)) if now.returncode==0 else None
        result=dict(dns=a.dns,as_of=a.as_of,horizon_days=a.horizon_days,current="pass" if now.returncode==0 else "fail",current_findings=diagnose(now) if now.returncode else [],horizon_findings=diagnose(future) if future and future.returncode else [])
        result["ready"]=not result["current_findings"] and not result["horizon_findings"]
    except (ValueError,OSError,subprocess.SubprocessError,OverflowError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
