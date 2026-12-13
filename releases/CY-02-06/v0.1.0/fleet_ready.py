# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',s):raise ValueError('invalid ID')
 return s
def date(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(s)
def version(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{1,6}(?:\.\d{1,6}){0,3}',s):raise ValueError('expected numeric dotted version')
 t=[int(x) for x in s.split('.')];return tuple(t+[0]*(4-len(t)))
def check(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected fields: '+f)
def readiness(data,today):
 at=date(today);check(data,'rules devices snapshots')
 if any(not isinstance(x,list) or len(x)>100000 for x in data.values()):raise ValueError('invalid list size')
 policies={};devices={};snap={};foreign=[]
 for x in data['rules']:
  check(x,'platform minimum_version encrypted managed freshness_days');k=ident(x['platform']);v=version(x['minimum_version']);age=x['freshness_days']
  if k in policies or type(age) is not int or not 0<=age<=3650 or any(type(x[a]) is not bool for a in ('encrypted','managed')):raise ValueError('invalid or duplicate platform rule')
  policies[k]=(v,age,x)
 for x in data['devices']:
  check(x,'id owner platform');k=ident(x['id']);ident(x['owner']);ident(x['platform'])
  if k in devices:raise ValueError('duplicate device')
  devices[k]=x
 for x in data['snapshots']:
  check(x,'id observed version encrypted managed');k=ident(x['id']);d=date(x['observed']);v=version(x['version'])
  if k in snap or d>at or any(type(x[a]) is not bool for a in ('encrypted','managed')):raise ValueError('duplicate snapshot, future date or invalid check')
  snap[k]=(d,v,x)
  if k not in devices:foreign.append(k)
 out=[];counts={s:0 for s in ('ready','missing','stale','unmapped','remediate')}
 for k,x in devices.items():
  p=policies.get(x['platform']);s=snap.get(k);problems=[]
  age=(at-s[0]).days if s else None
  if p is None:state='unmapped'
  elif s is None:state='missing'
  elif age>p[1]:state='stale'
  else:
   if s[1]<p[0]:problems.append('version_below_minimum')
   for f in ('encrypted','managed'):
    if p[2][f] and not s[2][f]:problems.append(f+'_required')
   state='remediate' if problems else 'ready'
  counts[state]+=1
  out.append(dict(id=k,owner=x['owner'],platform=x['platform'],state=state,days_since_observed=age,problems=problems))
 order=('remediate','stale','missing','unmapped','ready')
 out.sort(key=lambda x:(order.index(x['state']),x['platform'],x['id']))
 return dict(as_of=today,counts=counts,devices=out,unknown_snapshot_ids=sorted(foreign))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check offline device enrollment evidence against platform rules');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=readiness(parse(raw),a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True))
 return int(a.fail_on_issues and (bool(out['unknown_snapshot_ids']) or out['counts']['ready']!=len(out['devices'])))
if __name__=='__main__':raise SystemExit(main())
