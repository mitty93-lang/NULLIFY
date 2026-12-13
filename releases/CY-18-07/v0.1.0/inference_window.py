# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
EPOCH=dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,150}',x):raise ValueError('invalid identifier')
 return x
def stamp(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 t=dt.datetime.fromisoformat(x)
 if t<EPOCH:raise ValueError('timestamp before epoch')
 return int((t-EPOCH).total_seconds())
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected fields '+k)
def num(x,lo,hi):
 if type(x) is not int or not lo<=x<=hi:raise ValueError('invalid measurement integer')
 return x
def inspect(x):
 fields(x,'policies requests window_minutes');w=num(x['window_minutes'],1,1440)*60
 if any(not isinstance(x[k],list) or len(x[k])>200000 for k in ('policies','requests')):raise ValueError('invalid collection size')
 policy={};seen=set();groups={}
 for r in x['policies']:
  fields(r,'model min_samples max_p95_ms max_error_basis_points');k=label(r['model'])
  if k in policy:raise ValueError('duplicate model policy')
  policy[k]=(num(r['min_samples'],1,200000),num(r['max_p95_ms'],0,86400000),num(r['max_error_basis_points'],0,10000))
 for r in x['requests']:
  fields(r,'id model when latency_ms outcome')
  m=label(r['model']);i=label(r['id']);t=stamp(r['when']);lat=num(r['latency_ms'],0,86400000);status=r['outcome']
  k=(m,i)
  if k in seen or status not in ('ok','error','timeout'):raise ValueError('duplicate request or invalid outcome')
  seen.add(k);acc=groups.setdefault((t//w*w,m),[[],0]);acc[0].append(lat);acc[1]+=int(status!='ok')
 out=[]
 for (t,m),(ls,bad) in sorted(groups.items()):
  ls.sort();n=len(ls);p95=ls[(95*n+99)//100-1];p=policy.get(m);issues=[]
  if p is None:issues.append('unknown_model_policy')
  elif n<p[0]:issues.append('insufficient_samples')
  else:
   if p95>p[1]:issues.append('latency_budget_exceeded')
   if bad*10000>n*p[2]:issues.append('error_budget_exceeded')
  out.append(dict(start=(EPOCH+dt.timedelta(seconds=t)).isoformat().replace('+00:00','Z'),model=m,requests=n,errors=bad,p95_ms=p95,error_basis_points=round(bad*10000/n,2),issues=issues))
 missing=sorted(policy.keys()-{m for _,m in groups})
 return dict(window_minutes=w//60,windows=out,models_without_requests=missing,windows_with_issues=sum(bool(r['issues']) for r in out))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check offline AI inference reliability windows');p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  o=inspect(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_issues and bool(o['windows_with_issues'] or o['models_without_requests']))
if __name__=='__main__':raise SystemExit(main())
