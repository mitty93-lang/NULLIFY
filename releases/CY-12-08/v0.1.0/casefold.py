import argparse,json,sys,re
from collections import defaultdict
from datetime import datetime,timezone
def cases(d):
 if not isinstance(d,dict) or set(d)!={'alerts','owners','window_minutes'}:raise ValueError('invalid input')
 def token(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9_.-]{1,80}',s))
 def utc(t):
  if not isinstance(t,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',t):raise ValueError('invalid UTC timestamp')
  return datetime.fromisoformat(t[:-1]+'+00:00').astimezone(timezone.utc)
 a,o,w=(d[k] for k in ('alerts','owners','window_minutes'))
 if not isinstance(a,list) or len(a)>50000 or not isinstance(o,dict) or any(not token(k) or not token(v) for k,v in o.items()) or type(w) is not int or not 1<=w<=1440:raise ValueError('invalid alerts, owners or window')
 groups=defaultdict(list);ids=set()
 for r in a:
  if not isinstance(r,dict) or set(r)!={'id','asset','rule','severity','time'} or any(not token(r[k]) for k in ('id','asset','rule')) or r['id'] in ids or type(r['severity']) is not int or not 0<=r['severity']<=4:raise ValueError('invalid or duplicate alert')
  ids.add(r['id']);groups[(r['asset'],r['rule'])].append((utc(r['time']),r['id'],r['severity']))
 out=[]
 for (asset,rule),alerts in sorted(groups.items()):
  c=None
  for time,key,sev in sorted(alerts):
   if c is None or (time-start).total_seconds()>w*60:
    start=time;c={'case_id':key,'asset':asset,'rule':rule,'owner':o.get(asset),'first':time.isoformat(),'last':time.isoformat(),'severity':sev,'alert_ids':[]};out.append(c)
   c['last']=time.isoformat();c['severity']=max(sev,c['severity']);c['alert_ids'].append(key)
 out.sort(key=lambda x:(-x['severity'],x['first'],x['case_id']))
 return {'cases':out,'alerts_reconciled':len(ids),'unowned_cases':sum(n['owner'] is None for n in out)}
def unique(pairs):
 a={}
 for k,v in pairs:
  if k in a:raise ValueError('duplicate JSON key')
  a[k]=v
 return a
def main():
 p=argparse.ArgumentParser(description='CaseFold | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('export');a=p.parse_args()
 try:
  with open(a.export,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(cases(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('CaseFold:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
