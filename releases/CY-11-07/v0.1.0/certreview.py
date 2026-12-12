# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse, datetime as dt, hashlib, json, os, pathlib, re, ssl, subprocess, sys
ATTR='Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY'
LIMIT=1024*1024
PEM=re.compile(rb'\s*-----BEGIN CERTIFICATE-----\s+[A-Za-z0-9+/=\s]+-----END CERTIFICATE-----\s*')
def review(path, now, days):
    if not path.is_file(): raise ValueError('not a regular file')
    with path.open('rb') as f: raw=f.read(LIMIT+1)
    if len(raw)>LIMIT or not PEM.fullmatch(raw): raise ValueError('expected exactly one public PEM certificate, at most 1 MiB; no keys or bundles')
    proc=subprocess.run(['openssl','x509','-inform','PEM','-noout','-startdate','-enddate'],input=raw,capture_output=True,timeout=10,env={**os.environ,'LC_ALL':'C'})
    if proc.returncode: raise ValueError('invalid X.509 certificate')
    vals=dict(line.split('=',1) for line in proc.stdout.decode('ascii').splitlines() if '=' in line)
    start,end=(dt.datetime.fromtimestamp(ssl.cert_time_to_seconds(vals[k]),dt.timezone.utc) for k in ('notBefore','notAfter'))
    if end<start: raise ValueError('invalid validity interval')
    remaining=(end-now).total_seconds()
    status='NOT_YET_VALID' if now<start else 'EXPIRED' if remaining<=0 else 'RENEW_SOON' if remaining<=days*86400 else 'WITHIN_WINDOW'
    der=ssl.PEM_cert_to_DER_cert(raw.strip().decode('ascii'))
    return {'file':str(path),'sha256':hashlib.sha256(der).hexdigest(),'not_before':start.isoformat(),'not_after':end.isoformat(),'days_remaining':round(remaining/86400,3),'status':status}
def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Offline certificate validity and renewal window inventory');p.add_argument('certificates',nargs='+',type=pathlib.Path);p.add_argument('--days',type=int,default=30);a=p.parse_args(argv)
    if not 0<=a.days<=3650 or len(a.certificates)>1000:p.error('days must be 0..3650; at most 1000 files')
    now=dt.datetime.now(dt.timezone.utc);out=[]
    for path in a.certificates:
        try:out.append(review(path,now,a.days))
        except (ValueError,OSError,KeyError,subprocess.SubprocessError) as e:out.append({'file':str(path),'status':'ERROR','error':str(e)})
    print(json.dumps({'checked_at':now.isoformat(),'renewal_days':a.days,'certificates':out},sort_keys=True));return 2 if any(x['status']=='ERROR' for x in out) else 1 if any(x['status']!='WITHIN_WINDOW' for x in out) else 0
if __name__=='__main__':sys.exit(main())
