import argparse,json,re,sys
from datetime import datetime
from collections import defaultdict
def review(d):
 if not isinstance(d,dict) or set(d)!={'baseline','releases','events'}:raise ValueError('expected baseline, releases and events')
 def token(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9_.-]{1,80}',s))
 def time(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC time')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 b=d['baseline']
 if not isinstance(b,dict) or not 1<=len(b)<=2000 or any(not token(k) or not token(v) for k,v in b.items()):raise ValueError('invalid device baseline')
 r=d['releases'];events=d['events']; edges=set();order={}
 if not isinstance(r,list) or len(r)>10000 or not isinstance(events,list) or len(events)>50000:raise ValueError('invalid release or event inventory')
 for x in r:
  if not isinstance(x,dict) or set(x)!={'from','to','from_order','to_order'} or not token(x['from']) or not token(x['to']) or any(type(x[k]) is not int or not 0<=x[k]<=1000000 for k in ('from_order','to_order')) or x['to_order']<=x['from_order']:raise ValueError('invalid update release edge')
  edge=x['from'],x['to']
  if edge in edges:raise ValueError('duplicate edge')
  edges.add(edge)
  for k in ('from','to'):
   n=x[k+'_order'];build=x[k]
   if build in order and order[build]!=n:raise ValueError('inconsistent build sequence')
   order[build]=n
 if any(x not in order for x in b.values()):raise ValueError('baseline build absent from reference')
 groups=defaultdict(list);ids=set()
 for x in events:
  if not isinstance(x,dict) or set(x)!={'attempt','device','time','from','to','result'} or any(not token(x[k]) for k in ('attempt','device','from','to')) or x['attempt'] in ids or x['device'] not in b or x['result'] not in ('installed','download_failed','installation_failed','no_update'):raise ValueError('invalid or duplicate attempt')
  ids.add(x['attempt']);groups[x['device']].append((time(x['time']),x['attempt'],x))
 out={}
 for device,initial in sorted(b.items()):
  last=None;expected=initial;timeline=[];failures=[]
  for now,_,x in sorted(groups[device]):
   if last==now:raise ValueError('ambiguous same-time attempts')
   last=now;a,z=x['from'],x['to'];res=x['result'];notes=[]
   if a!=expected:notes.append('start_disagrees_with_last_verified')
   if res=='no_update':
    if z!=a:notes.append('no_update_reports_a_target_change')
   else:
    if (a,z) not in edges:notes.append('transition_not_in_reference')
    if res=='installed':
     if not notes:expected=z
    else:failures.append(res)
   timeline.append({'attempt':x['attempt'],'observed_at':now.isoformat(),'result':res,'expected_after':expected,'review':notes})
  out[device]={'reference_consistent_build':expected,'download_failures':failures.count('download_failed'),'installation_failures':failures.count('installation_failed'),'attempts':timeline}
 return {'devices':out}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='UpdateTrail | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(review(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('UpdateTrail:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
