import argparse,json,re,sys
from collections import Counter
from datetime import datetime
def assess(d):
 if not isinstance(d,dict) or set(d)!={'plan','objectives','records'}:raise ValueError('invalid recovery evidence')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def stamp(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC seconds')
  return datetime.fromisoformat(x[:-1]+'+00:00')
 def arr(x):
  if not isinstance(x,list) or len(x)>50000:raise ValueError('invalid row array')
  return x
 p=d['plan'];services={};goals={};events={};seen=set()
 if not isinstance(p,dict) or not isinstance(p.get('blocked'),dict):raise ValueError('invalid RestartWaves result')
 for i,q in enumerate(arr(p.get('waves')),1):
  for k in arr(q):
   if not tok(k) or k in services:raise ValueError('invalid or duplicate planned service')
   services[k]=i
 if type(p.get('planned_services')) is not int or p['planned_services']!=len(services):raise ValueError('plan count mismatch')
 for k in p['blocked']:
  if not tok(k) or k in services:raise ValueError('invalid held service')
  services[k]=None
 for x in arr(d['objectives']):
  if not isinstance(x,dict) or set(x)!={'service','rto_seconds'} or not tok(x['service']) or x['service'] not in services or x['service'] in goals or type(x['rto_seconds']) is not int or not 1<=x['rto_seconds']<=604800:raise ValueError('invalid recovery target')
  goals[x['service']]=x['rto_seconds']
 for x in arr(d['records']):
  if not isinstance(x,dict) or set(x)!={'service','receipt','start','finish','outcome','evidence_sha256'} or any(not tok(x[k]) for k in ('service','receipt')) or x['service'] not in services or x['service'] in events or x['receipt'] in seen or x['outcome'] not in ('verified','failed','aborted') or not isinstance(x['evidence_sha256'],str) or not re.fullmatch('[a-f0-9]{64}',x['evidence_sha256']):raise ValueError('invalid or duplicate test receipt')
  a,b=stamp(x['start']),stamp(x['finish'])
  if b<=a:raise ValueError('invalid execution interval')
  seen.add(x['receipt']);events[x['service']]=(a,b,x)
 waves={}
 for k,(a,b,x) in events.items():
  w=services[k]
  if w is not None:waves[w]=max(b,waves.get(w,b))
 prefix={};end=None;closed=0;expected={}
 for k,i in services.items():
  if i is not None:expected[i]=expected.get(i,0)+1
 verified=Counter(services[k] for k,r in events.items() if services[k] is not None and r[2]['outcome']=='verified')
 for i in sorted(expected):
  prefix[i]=(end,closed==i-1)
  if verified[i]==expected[i] and closed==i-1:closed=i
  if i in waves:end=max(end,waves[i]) if end is not None else waves[i]
 out=[]
 for k,i in sorted(services.items()):
  e=events.get(k);goal=goals.get(k);reasons=[];seconds=None
  if i is None:reasons.append('held_service_ran' if e else 'held_in_plan')
  else:
   if goal is None:reasons.append('no_recovery_target')
   if e is None:reasons.append('missing_test_receipt')
   else:
    a,b,x=e;seconds=int((b-a).total_seconds());limit,prior_complete=prefix[i]
    if not prior_complete:reasons.append('prior_wave_not_completely_verified')
    if limit is not None and a<limit:reasons.append('overlapped_earlier_wave')
    if x['outcome']!='verified':reasons.append('restore_'+x['outcome'])
    if goal is not None and seconds>goal:reasons.append('target_exceeded')
  out.append({'service':k,'wave':i,'elapsed_seconds':seconds,'target_seconds':goal,'receipt':e[2]['receipt'] if e else None,'evidence_sha256':e[2]['evidence_sha256'] if e else None,'status':'review' if reasons else 'verified_record','reasons':reasons})
 return {'services':out,'counts':dict(sorted(Counter(x['status'] for x in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='CleanRoomReceipt | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(assess(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('CleanRoomReceipt:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
