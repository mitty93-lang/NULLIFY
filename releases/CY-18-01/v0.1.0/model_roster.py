# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def token(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,160}',x):raise ValueError('invalid identifier')
 return x
def digest(x):
 if not isinstance(x,str) or not re.fullmatch(r'[0-9a-fA-F]{64}',x):raise ValueError('expected SHA-256 hex')
 return x.lower()
def exact(o,k):
 if not isinstance(o,dict) or set(o)!=set(k.split()):raise ValueError('invalid fields; expected '+k)
def roster(doc):
 exact(doc,'registry deployments')
 r,d=doc['registry'],doc['deployments']
 if any(not isinstance(x,list) or len(x)>100000 for x in (r,d)):raise ValueError('expected arrays under 100000 records')
 records={}; approved=set(); used=set(); seen=set(); rows=[]
 for e in r:
  exact(e,'model version sha256 owner state allowed_environments')
  key=tuple(token(e[k]) for k in ('model','version'));h=digest(e['sha256'])
  owner=e['owner']
  if owner is not None:token(owner)
  if key in records:raise ValueError('duplicate model/version')
  if e['state'] not in ('approved','retired'):raise ValueError('invalid registry state')
  env=e['allowed_environments']
  if not isinstance(env,list) or len(env)>200:raise ValueError('invalid allowed environments')
  s={token(v) for v in env}
  if len(s)!=len(env):raise ValueError('duplicate allowed environment')
  records[key]=(h,owner,e['state'],s)
  if e['state']=='approved':approved.add(key)
 for x in d:
  exact(x,'deployment model version sha256 environment')
  dp=token(x['deployment']); key=tuple(token(x[k]) for k in ('model','version'));h=digest(x['sha256']);env=token(x['environment'])
  if dp in seen:raise ValueError('duplicate deployment ID')
  seen.add(dp); reg=records.get(key); findings=[]
  owner=None
  if reg is None:findings.append('unregistered')
  else:
   wanted,owner,state,allowed=reg
   if state=='retired':findings.append('retired_version')
   if h!=wanted:findings.append('hash_mismatch')
   if env not in allowed:findings.append('environment_not_allowed')
   if owner is None:findings.append('owner_missing')
   if not findings:used.add(key)
  rows.append(dict(deployment=dp,model=key[0],version=key[1],environment=env,owner=owner,issues=findings))
 rows.sort(key=lambda x:(not x['issues'],x['deployment']))
 not_seen=sorted(approved-used)
 return dict(deployments=rows,issues=sum(bool(x['issues']) for x in rows),approved_without_verified_deployment=[dict(model=x,version=y) for x,y in not_seen])
def parse(b):
 def pairs(x):
  out={}
  for k,v in x:
   if k in out:raise ValueError('duplicate JSON key')
   out[k]=v
  return out
 return json.loads(b,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Reconcile model inventory with offline deployment exports');p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(32000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(32000001)
  if len(raw)>32000000:raise ValueError('input exceeds 32 MB')
  out=roster(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_issues and out['issues']>0)
if __name__=='__main__':raise SystemExit(main())
