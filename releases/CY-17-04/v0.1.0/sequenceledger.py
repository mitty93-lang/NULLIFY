import argparse,json,re,sys,math
from datetime import datetime
from collections import Counter,defaultdict
def pairs(d):
 if not isinstance(d,dict) or set(d)!={'events','max_roundtrip_ms'}:raise ValueError('expected events and max_roundtrip_ms')
 cap=d['max_roundtrip_ms'];events=d['events']
 if type(cap) is not int or not 1<=cap<=3600000 or not isinstance(events,list) or len(events)>50000:raise ValueError('invalid event arrays or limit')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def just_ms(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z',s):raise ValueError('expected UTC timestamp with milliseconds')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 groups=defaultdict(dict)
 for x in events:
  if not isinstance(x,dict) or set(x)!={'segment','protocol','session','exchange','phase','observed','result'} or any(not tok(x[k]) for k in ('segment','protocol','session','exchange')) or x['phase'] not in ('request','response') or (x['phase']=='request' and x['result'] is not None) or (x['phase']=='response' and x['result'] not in ('ok','error','unknown')):raise ValueError('invalid protocol metadata row')
  k=tuple(x[i] for i in ('segment','protocol','session','exchange'))
  if x['phase'] in groups[k]:raise ValueError('duplicate exchange stage')
  groups[k][x['phase']]=(just_ms(x['observed']),x['result'])
 buckets=defaultdict(list);out=[]
 for (seg,protocol,s,e),g in sorted(groups.items()):
  a,b=(g.get(k) for k in ('request','response'));ms=None;status=None
  bucket=buckets[(seg,protocol)]
  if a is None:state='request_not_observed'
  elif b is None:state='response_not_observed'
  else:
   t=b[0]-a[0]
   if t.days<0:state='response_precedes_request'
   else:
    ms=t.days*86400000+t.seconds*1000+t.microseconds//1000;status=b[1]
    state='outside_roundtrip_budget' if ms>cap else 'paired'
    bucket.append(ms)
  out.append({'segment':seg,'protocol':protocol,'session':s,'exchange':e,'state':state,'duration_ms':ms,'response_result':status})
 stats=[]
 for (seg,p),rows in sorted(buckets.items()):
  x=sorted(rows)
  stats.append({'segment':seg,'protocol':p,'valid_pairs':len(x),'p50_ms':x[math.ceil(len(x)*.5)-1] if x else None,'p95_ms':x[math.ceil(len(x)*.95)-1] if x else None})
 return {'exchanges':out,'counts':dict(sorted(Counter(r['state'] for r in out).items())),'latencies':stats}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='SequenceLedger | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(pairs(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('SequenceLedger:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
