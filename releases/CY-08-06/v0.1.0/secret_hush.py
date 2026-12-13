# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
PEM=re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----')
ASSIGN=re.compile(rb'^\s*(?:export\s+)?["\x27]?([a-zA-Z][a-zA-Z0-9_.-]{0,80})["\x27]?\s*[:=]\s*(.*?)\s*[,;]?\s*$')
NAMES={b'password',b'passwd',b'api_key',b'apikey',b'client_secret',b'access_token',b'auth_token',b'private_key',b'secret_key'}
PLACE={b'password',b'changeme',b'replace_me',b'your_token',b'your_api_key',b'<token>',b'<password>',b'example',b'none',b'null',b'false'}
def scan(stream):
 out=[];nbytes=0
 for i in range(200001):
  line=stream.readline(65537)
  if not line:break
  nbytes+=len(line)
  if i>=200000 or len(line)>65536 or nbytes>32*1024**2:raise ValueError('input limit exceeded')
  if b'\0' in line:raise ValueError('binary input not supported')
  if PEM.search(line):
   out.append(dict(line=i+1,kind='private_key_header'));continue
  m=ASSIGN.match(line)
  if not m:continue
  name=m[1].lower().replace(b'-',b'_');v=m[2].strip()
  if name not in NAMES and not any(name.endswith(b'_'+k) for k in NAMES):continue
  if len(v)>=2 and v[:1] in (b'"',b"'") and v[-1:]==v[:1]:v=v[1:-1].strip()
  elif b'#' in v:v=v.split(b'#',1)[0].rstrip()
  if len(v)<8 or v.lower() in PLACE or v.startswith((b'$',b'os.environ',b'process.env',b'getenv(',b'{{')):continue
  out.append(dict(line=i+1,kind='credential_like_assignment'))
 return dict(findings=out,total_findings=len(out))
def main():
 p=argparse.ArgumentParser(description='Review one local text file without printing credential values')
 p.add_argument('source');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':o=scan(sys.stdin.buffer)
  else:
   with open(a.source,'rb') as f:o=scan(f)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not a.report_only and bool(o['findings']))
if __name__=='__main__':raise SystemExit(main())
