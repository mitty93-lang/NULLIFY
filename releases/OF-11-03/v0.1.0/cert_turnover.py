# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review public certificate pin and enrollment/renewal dates offline."""
import argparse,datetime as dt,json,os,re,subprocess,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def pem_check(blob):
    if not re.fullmatch(rb"-----BEGIN CERTIFICATE-----\r?\n(?:[A-Za-z0-9+/=]+\r?\n)+-----END CERTIFICATE-----[ \t\r\n]*",blob):
        raise ValueError("expected a single public PEM certificate")
def parsed(label,data):
    for line in data.splitlines():
        if line.lower().startswith(label.lower()+"="):return line.partition("=")[2]
    raise ValueError("OpenSSL output missing "+label)
def assess(pin,actual,at,first,last,days):
    if first>last:raise ValueError("invalid validity interval")
    flags=[]
    if pin!=actual:flags.append("fingerprint_mismatch")
    if at<first:flags.append("not_yet_valid")
    elif at>last:flags.append("expired")
    elif (last-at).days<=days:flags.append("renewal_due")
    return flags
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("certificate",type=Path);p.add_argument("expected_sha256")
    p.add_argument("--as-of",required=True);p.add_argument("--window-days",type=int,default=30)
    a=p.parse_args();print("Created by "+CREDIT,file=sys.stderr)
    try:
        if not re.fullmatch(r"[a-f0-9A-F]{64}",a.expected_sha256) or not 0<=a.window_days<=3660:raise ValueError("invalid fingerprint or window")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d",a.as_of):raise ValueError("as-of must be YYYY-MM-DD")
        at=dt.date.fromisoformat(a.as_of)
        with a.certificate.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("certificate too large")
        pem_check(b)
        env={"PATH":os.environ["PATH"],"LC_ALL":"C","OPENSSL_CONF":os.devnull}
        r=subprocess.run(["openssl","x509","-noout","-startdate","-enddate","-fingerprint","-sha256"],input=b,capture_output=True,timeout=10,env=env)
        if r.returncode!=0:raise ValueError("unable to decode certificate")
        s=r.stdout.decode("ascii")
        pin=parsed("sha256 Fingerprint",s).replace(":","").lower()
        if not re.fullmatch(r"[0-9a-f]{64}",pin):raise ValueError("unexpected OpenSSL fingerprint")
        first,last=[dt.datetime.strptime(parsed(x,s),"%b %d %H:%M:%S %Y GMT").date() for x in ("notBefore","notAfter")]
        flags=assess(a.expected_sha256.lower(),pin,at,first,last,a.window_days)
        print(json.dumps(dict(schema="cert-turnover/v1",as_of=a.as_of,not_before=first.isoformat(),not_after=last.isoformat(),flags=flags),indent=2))
        return int(bool(flags))
    except (ValueError,OSError,KeyError,subprocess.TimeoutExpired) as e:print("CertTurnover: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
