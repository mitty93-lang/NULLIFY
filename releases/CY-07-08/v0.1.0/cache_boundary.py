# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',s):raise ValueError('invalid route label')
 return s
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected '+k)
def number(x,cap):
 if type(x) is not int or not 0<=x<=cap:raise ValueError('invalid nonnegative TTL')
 return x
def audit(d):
 fields(d,'expected observed')
 if any(not isinstance(x,list) or len(x)>50000 for x in d.values()):raise ValueError('invalid row count')
 p={};seen=set();out=[];cap=365*24*3600
 for x in d['expected']:
  fields(x,'id cache_allowed max_ttl require_auth_bypass require_cookie_bypass')
  k=ident(x['id'])
  if k in p or any(type(x[z]) is not bool for z in ('cache_allowed','require_auth_bypass','require_cookie_bypass')):raise ValueError('invalid or duplicate policy')
  number(x['max_ttl'],cap);p[k]=x
 for x in d['observed']:
  fields(x,'id cache_enabled ttl auth_bypass cookie_bypass');k=ident(x['id'])
  if k in seen or any(x[z] is not None and type(x[z]) is not bool for z in ('cache_enabled','auth_bypass','cookie_bypass')):raise ValueError('invalid or duplicate observed row')
  if x['ttl'] is not None:number(x['ttl'],cap)
  seen.add(k);r=p.get(k);issues=[]
  if r is None:issues.append('unknown_route_class')
  elif x['cache_enabled'] is None:issues.append('unknown_cache_state')
  elif x['cache_enabled']:
   if not r['cache_allowed']:issues.append('cache_disallowed')
   if x['ttl'] is None:issues.append('unknown_ttl')
   elif x['ttl']>r['max_ttl']:issues.append('ttl_above_policy')
   for field in ('auth_bypass','cookie_bypass'):
    if r['require_'+field] and x[field] is not True:issues.append(field+('_unknown' if x[field] is None else '_disabled'))
  out.append(dict(id=k,issues=issues))
 out.extend(dict(id=k,issues=['missing_observed_route']) for k in p.keys()-seen)
 out.sort(key=lambda x:(not x['issues'],x['id']))
 return dict(routes=out,routes_with_issues=sum(bool(x['issues']) for x in out))
def parse(b):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(b,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check exported edge cache settings against local policy')
 p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true');a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:b=f.read(16000001)
  if len(b)>16000000:raise ValueError('input exceeds 16 MB')
  o=audit(parse(b))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_issues and o['routes_with_issues']>0)
if __name__=='__main__':raise SystemExit(main())
