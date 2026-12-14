import argparse,base64,hashlib,hmac,json,re,shutil,subprocess,sys,tempfile
from datetime import datetime
from pathlib import Path
def read(path,limit):
 with open(path,'rb') as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError('input size exceeds limit')
 return b
def parse(b):
 def unique(pairs):
  d={}
  for k,v in pairs:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 return json.loads(b.decode('utf-8'),object_pairs_hook=unique)
def assess(policy,statement,key,sig,openssl):
 if not isinstance(policy,dict) or set(policy)!={'device','challenge','expected_measurement','now','max_age_seconds','key_sha256'}:raise ValueError('invalid verifier policy')
 s=parse(statement)
 if not isinstance(s,dict) or set(s)!={'device','challenge','measurement','issued'}:raise ValueError('invalid statement')
 def token(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def hx(x):return isinstance(x,str) and bool(re.fullmatch('[a-f0-9]{64}',x))
 def ts(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC timestamp')
  return datetime.fromisoformat(x[:-1]+'+00:00')
 if any(not hx(x) for x in (policy['challenge'],policy['expected_measurement'],policy['key_sha256'],s['challenge'],s['measurement'])) or not token(policy['device']) or not token(s['device']) or type(policy['max_age_seconds']) is not int or not 1<=policy['max_age_seconds']<=86400:raise ValueError('invalid pin or attestation bounds')
 if not re.fullmatch(rb'[a-f0-9]{128}\n?',sig):raise ValueError('expected a 64-byte hex signature')
 match=re.fullmatch(rb'-----BEGIN PUBLIC KEY-----\r?\n([A-Za-z0-9+/]{59}=)\r?\n-----END PUBLIC KEY-----(?:\r?\n)?',key)
 if match is None:raise ValueError('expected the canonical Ed25519 public PEM shape')
 der=base64.b64decode(match[1],validate=True)
 if len(der)!=44 or not der.startswith(bytes.fromhex('302a300506032b6570032100')):raise ValueError('public key is not Ed25519')
 reasons=[]
 if not hmac.compare_digest(hashlib.sha256(key).hexdigest(),policy['key_sha256']):reasons.append('public_key_pin_mismatch')
 if s['device']!=policy['device']:reasons.append('device_mismatch')
 if not hmac.compare_digest(s['challenge'],policy['challenge']):reasons.append('challenge_mismatch')
 if not hmac.compare_digest(s['measurement'],policy['expected_measurement']):reasons.append('measurement_mismatch')
 ago=int((ts(policy['now'])-ts(s['issued'])).total_seconds())
 if ago<0 or ago>policy['max_age_seconds']:reasons.append('outside_freshness_window')
 if reasons:return {'verified':False,'checks_failed':reasons,'signature_checked':False}
 with tempfile.TemporaryDirectory() as temp:
  f=Path(temp); k=f/'key.pem';m=f/'statement';h=f/'signature';k.write_bytes(key);m.write_bytes(statement);h.write_bytes(bytes.fromhex(sig.decode().strip()))
  r=subprocess.run([openssl,'pkeyutl','-verify','-pubin','-inkey',str(k),'-rawin','-in',str(m),'-sigfile',str(h)],capture_output=True,timeout=15,check=False)
  if r.returncode not in (0,1):raise ValueError('OpenSSL verification command failed')
 return {'verified':r.returncode==0,'checks_failed':[] if r.returncode==0 else ['signature_rejected'],'signature_checked':True}
def main():
 a=argparse.ArgumentParser(description='AttestAnchor | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
 for k in ('policy','statement','public_key','signature'):a.add_argument(k)
 p=a.parse_args()
 try:
  openssl=shutil.which('openssl')
  if not openssl:raise ValueError('OpenSSL 3 with Ed25519 support is required')
  r=assess(parse(read(p.policy,8192)),read(p.statement,8192),read(p.public_key,4096),read(p.signature,256),openssl)
  print(json.dumps(r,indent=2));return 0 if r['verified'] else 1
 except (ValueError,OSError,RecursionError,subprocess.SubprocessError) as e:print('AttestAnchor:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
