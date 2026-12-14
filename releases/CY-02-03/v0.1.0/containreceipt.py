import argparse,json,sys,re
from datetime import datetime
from collections import defaultdict,Counter
KINDS={'quarantine','release'}
def ledger(d):
 if not isinstance(d,dict) or set(d)!={'as_of','maximum_delay_minutes','orders','observations'}:raise ValueError('invalid evidence envelope')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',x))
 def instant(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC timestamp')
  return datetime.fromisoformat(x[:-1]+'+00:00')
 now=instant(d['as_of']);delay=d['maximum_delay_minutes']
 if type(delay) is not int or not 1<=delay<=1440 or any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('orders','observations')):raise ValueError('invalid event limits')
 orders={};hosts=defaultdict(list);dates={};obs=defaultdict(list);seen=set()
 for r in d['orders']:
  if not isinstance(r,dict) or set(r)!={'order','endpoint','requested','desired','approved_by'} or any(not tok(r[k]) for k in ('order','endpoint','approved_by')) or r['order'] in orders or not isinstance(r['desired'],str) or r['desired'] not in KINDS:raise ValueError('invalid or duplicate recorded order')
  t=instant(r['requested']);k=(r['endpoint'],t)
  if t>now or k in dates:raise ValueError('future or simultaneous orders')
  dates[k]=r['order'];orders[r['order']]=(r,t);hosts[r['endpoint']].append((t,r['order']))
 for e in d['observations']:
  if not isinstance(e,dict) or set(e)!={'receipt','order','endpoint','observed','state','evidence_sha256'} or any(not tok(e[k]) for k in ('receipt','order','endpoint')) or e['receipt'] in seen or e['order'] not in orders or e['state'] not in ('quarantine','release','unknown') or not isinstance(e['evidence_sha256'],str) or not re.fullmatch('[a-f0-9]{64}',e['evidence_sha256']):raise ValueError('invalid, duplicate or dangling observation')
  t=instant(e['observed'])
  if t>now:raise ValueError('future observation')
  seen.add(e['receipt']);obs[e['order']].append((t,e['receipt'],e))
 out=[]
 for _,items in sorted(hosts.items()):
  items.sort()
  for i,(opened,k) in enumerate(items):
   order=orders[k][0];closed=items[i+1][0] if i+1<len(items) else None;accepted=[];outside=[]
   for t,r,e in sorted(obs[k]):
    if e['endpoint']!=order['endpoint'] or t<opened or (closed is not None and t>=closed):outside.append(r)
    else:accepted.append((t,r,e))
   if any(accepted[j][0]==accepted[j-1][0] for j in range(1,len(accepted))):raise ValueError('ambiguous same-time evidence within order')
   v=accepted[-1] if accepted else None
   age=int(((v[0] if v else (closed or now))-opened).total_seconds())
   if v is None:state='no_relevant_observation'
   elif v[2]['state']=='unknown':state='observed_state_unknown'
   elif v[2]['state']!=order['desired']:state='contradictory_observed_state'
   else:state='observed_match_late' if age>delay*60 else 'observed_match'
   out.append({'endpoint':order['endpoint'],'order':k,'superseded':closed is not None,'state':state,'elapsed_seconds':age,'receipt':v[1] if v else None,'receipt_sha256':v[2]['evidence_sha256'] if v else None,'out_of_scope_receipts':outside})
 return {'orders':out,'counts':dict(sorted(Counter(r['state'] for r in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='ContainReceipt | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(ledger(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('ContainReceipt:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
