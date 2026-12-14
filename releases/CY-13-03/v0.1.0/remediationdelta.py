import argparse,json,re,sys
from datetime import date
from collections import Counter
def review(d):
 if not isinstance(d,dict) or set(d)!={'baseline','current','verification'}:raise ValueError('invalid reconciliation input')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 def arr(a):
  if not isinstance(a,list) or len(a)>50000:raise ValueError('invalid record list')
  return a
 def sample(s):
  if not isinstance(s,dict) or set(s)!={'date','assets','findings'}:raise ValueError('invalid saved assessment snapshot')
  when=day(s['date']);assets={};saved={}
  for a in arr(s['assets']):
   if not isinstance(a,dict) or set(a)!={'asset','coverage'} or not tok(a['asset']) or a['asset'] in assets or a['coverage'] not in ('complete','partial','not_assessed'):raise ValueError('invalid asset coverage')
   assets[a['asset']]=a['coverage']
  for x in arr(s['findings']):
   if not isinstance(x,dict) or set(x)!={'asset','finding','severity','owner'} or any(not tok(x[k]) for k in ('asset','finding','owner')) or x['asset'] not in assets or assets[x['asset']]=='not_assessed' or type(x['severity']) is not int or not 0<=x['severity']<=4:raise ValueError('invalid finding')
   k=x['asset'],x['finding']
   if k in saved:raise ValueError('duplicate finding')
   saved[k]=x
  return when,assets,saved
 t0,_,base=sample(d['baseline']);t1,assets,cur=sample(d['current'])
 if t1<=t0:raise ValueError('current evidence must be later')
 fixes={};seen=set()
 for r in arr(d['verification']):
  if not isinstance(r,dict) or set(r)!={'asset','finding','receipt','verified','result'} or any(not tok(r[k]) for k in ('asset','finding','receipt')) or r['receipt'] in seen or r['result'] not in ('confirmed_fixed','still_present','inconclusive'):raise ValueError('invalid verification receipt')
  k=r['asset'],r['finding'];t=day(r['verified'])
  if k not in base or k in fixes or not t0<t<=t1:raise ValueError('unknown, duplicate or out-of-window verification')
  fixes[k]=r;seen.add(r['receipt'])
 out=[]
 for k in sorted(base.keys()|cur.keys()):
  a,b=base.get(k),cur.get(k);v=fixes.get(k)
  if b is not None:
   status='new_observation' if a is None else ('contradictory_evidence' if v and v['result']=='confirmed_fixed' else 'still_observed')
  elif v and v['result']=='still_present':status='present_per_receipt'
  elif assets.get(k[0])!='complete':status='incomplete_current_coverage'
  elif v and v['result']=='confirmed_fixed':status='fix_verified'
  else:status='absent_without_confirmation'
  r=b if b is not None else a
  out.append({'asset':k[0],'finding':k[1],'severity':r['severity'],'owner':r['owner'],'state':status,'receipt':v['receipt'] if v else None})
 return {'baseline':t0.isoformat(),'current':t1.isoformat(),'results':sorted(out,key=lambda r:(-r['severity'],r['asset'],r['finding'])),'counts':dict(sorted(Counter(r['state'] for r in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='RemediationDelta | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(review(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('RemediationDelta:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
