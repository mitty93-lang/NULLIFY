import argparse,json,re,sys
from collections import Counter,defaultdict
STATES={'request_not_observed','response_not_observed','response_precedes_request','outside_roundtrip_budget','paired'}
def triage(d):
 if not isinstance(d,dict) or set(d)!={'ledger','routes'}:raise ValueError('invalid triage envelope')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def arr(x,limit=50000):
  if not isinstance(x,list) or len(x)>limit:raise ValueError('invalid row array')
  return x
 l=d['ledger'];routes={};obs=defaultdict(list);latency={};seen=set()
 if not isinstance(l,dict) or set(l)!={'exchanges','counts','latencies'}:raise ValueError('invalid SequenceLedger report')
 for x in arr(d['routes'],10000):
  if not isinstance(x,dict) or set(x)!={'segment','protocol','owner','min_valid_pairs','p95_budget_ms'} or any(not tok(x[k]) for k in ('segment','protocol','owner')) or type(x['min_valid_pairs']) is not int or not 1<=x['min_valid_pairs']<=50000 or type(x['p95_budget_ms']) is not int or not 1<=x['p95_budget_ms']<=3600000:raise ValueError('invalid route policy')
  k=x['segment'],x['protocol']
  if k in routes:raise ValueError('duplicate route')
  routes[k]=x
 for x in arr(l['exchanges']):
  if not isinstance(x,dict) or set(x)!={'segment','protocol','session','exchange','state','duration_ms','response_result'} or any(not tok(x[k]) for k in ('segment','protocol','session','exchange')) or not isinstance(x['state'],str) or x['state'] not in STATES:raise ValueError('invalid exchange summary')
  k=x['segment'],x['protocol'];i=(*k,x['session'],x['exchange']);ms=x['duration_ms']
  if i in seen:raise ValueError('duplicate exchange')
  seen.add(i)
  if x['state'] in ('paired','outside_roundtrip_budget'):
   if type(ms) is not int or ms<0 or x['response_result'] not in ('ok','error','unknown'):raise ValueError('invalid measured roundtrip')
  elif ms is not None or x['response_result'] is not None:raise ValueError('incomplete exchange cannot claim a measured result')
  obs[k].append(x)
 if l['counts']!=dict(Counter(x['state'] for a in obs.values() for x in a)):raise ValueError('exchange totals mismatch')
 for x in arr(l['latencies']):
  if not isinstance(x,dict) or set(x)!={'segment','protocol','valid_pairs','p50_ms','p95_ms'} or any(not tok(x[k]) for k in ('segment','protocol')) or type(x['valid_pairs']) is not int or not 0<=x['valid_pairs']<=50000:raise ValueError('invalid latency summary')
  k=x['segment'],x['protocol']
  if k in latency or k not in obs:raise ValueError('duplicate or unknown latency series')
  measures=sorted(r['duration_ms'] for r in obs[k] if r['duration_ms'] is not None);n=len(measures)
  if x['valid_pairs']!=n:raise ValueError('latency sample count mismatch')
  for pct,field in ((50,'p50_ms'),(95,'p95_ms')):
   actual=measures[(pct*n+99)//100-1] if n else None
   if x[field]!=actual or (actual is not None and type(x[field]) is not int):raise ValueError('latency percentile mismatch')
  latency[k]=x
 if obs.keys()!=latency.keys():raise ValueError('missing latency series')
 result=[]
 for k in sorted(routes.keys()|obs.keys()):
  r=routes.get(k);a=obs.get(k,[]);summary=latency.get(k);notes=[];errors=sum(x['response_result']=='error' for x in a);bad=sum(x['duration_ms'] is None for x in a)
  if r is None:notes.append('no_assigned_owner')
  if not a:notes.append('no_observations')
  if bad:notes.append('collector_or_clock_review')
  if errors:notes.append('error_responses_observed')
  if r is not None and summary is not None:
   if summary['valid_pairs']<r['min_valid_pairs']:notes.append('latency_sample_too_small')
   elif summary['p95_ms']>r['p95_budget_ms']:notes.append('p95_above_budget')
  result.append({'segment':k[0],'protocol':k[1],'owner':r['owner'] if r else None,'valid_pairs':summary['valid_pairs'] if summary else 0,'unpaired_or_invalid':bad,'error_responses':errors,'review':notes})
 return {'routes':result,'reason_counts':dict(sorted(Counter(z for x in result for z in x['review']).items()))}
def unique(p):
 o={}
 for k,v in p:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='PlantTriage | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(triage(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('PlantTriage:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
