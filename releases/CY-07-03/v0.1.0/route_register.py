# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
METHODS=('GET','POST','PUT','DELETE','PATCH','HEAD','OPTIONS','CONNECT','TRACE')
EXPOSURE=('private','partner','public')
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9._:@-]{1,120}',s):raise ValueError('invalid service or ownership identifier')
 return s
def route(s):
 if not isinstance(s,str) or not s.startswith('/') or len(s)>500:raise ValueError('invalid route')
 if s=='/':return s
 for p in s[1:].split('/'):
  if p in ('','.','..') or not re.fullmatch(r'[a-zA-Z0-9._~:-]+|\{[a-zA-Z_][a-zA-Z0-9_]{0,63}\}',p):raise ValueError('invalid route segment')
 return s
def key(x):
 if x['method'] not in METHODS:raise ValueError('unsupported method')
 return token(x['service']),x['method'],route(x['path'])
def report(x):
 if not isinstance(x,dict) or set(x)!={'declared','gateway'}:raise ValueError('expected declared and gateway arrays')
 out={};maps={}
 for kind in ('declared','gateway'):
  rows=x[kind];m={}
  if not isinstance(rows,list) or len(rows)>100000:raise ValueError('invalid row count')
  for row in rows:
   if not isinstance(row,dict) or set(row)!={'service','method','path','exposure','owner'}:raise ValueError('invalid route record fields')
   k=key(row)
   if k in m:raise ValueError('duplicate route in '+kind)
   if row['exposure'] not in EXPOSURE:raise ValueError('invalid exposure')
   if row['owner'] is not None:token(row['owner'])
   m[k]=row
  maps[kind]=m
 expected,actual=maps['declared'],maps['gateway'];tot={}
 for k in sorted(expected.keys() | actual.keys()):
  e=expected.get(k);a=actual.get(k);issues=[]
  if a is None:issues.append('not_seen')
  elif e is None:issues.append('undeclared')
  else:
   ne,na=EXPOSURE.index(e['exposure']),EXPOSURE.index(a['exposure'])
   if na>ne:issues.append('exposure_broadened')
   elif na<ne:issues.append('exposure_narrowed')
   if e['owner']!=a['owner']:issues.append('owner_changed')
  if a is not None and a['owner'] is None:issues.append('observed_owner_missing')
  for f in issues:tot[f]=tot.get(f,0)+1
  out[k]=dict(service=k[0],method=k[1],path=k[2],declared_exposure=e['exposure'] if e else None,gateway_exposure=a['exposure'] if a else None,declared_owner=e['owner'] if e else None,gateway_owner=a['owner'] if a else None,issues=issues)
 rows=sorted(out.values(),key=lambda y:(not y['issues'],y['service'],y['method'],y['path']))
 return dict(routes=rows,issue_counts=tot,routes_with_issues=sum(bool(y['issues']) for y in rows))
def parse(raw):
 def pairs(a):
  result={}
  for k,v in a:
   if k in result:raise ValueError('duplicate JSON key')
   result[k]=v
  return result
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check API route inventory against an offline gateway export');p.add_argument('source');p.add_argument('--fail-on-drift',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(32000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(32000001)
  if len(raw)>32000000:raise ValueError('input exceeds 32 MB')
  r=report(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True));return int(a.fail_on_drift and r['routes_with_issues']>0)
if __name__=='__main__':raise SystemExit(main())
