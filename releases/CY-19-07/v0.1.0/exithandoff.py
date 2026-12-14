import argparse,json,re,sys
from collections import Counter,defaultdict
from datetime import datetime,timedelta
def queue(d):
 if not isinstance(d,dict) or set(d)!={'as_of','owners','departures','assignments','receipts'}:raise ValueError('invalid service export')
 def tok(v):return isinstance(v,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',v))
 def time(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('UTC seconds required')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 now=time(d['as_of']);owners={};leaves={};inventory={};proof=defaultdict(list)
 if any(not isinstance(v,list) or len(v)>50000 for k,v in d.items() if k!='as_of'):raise ValueError('invalid export arrays')
 for r in d['owners']:
  if not isinstance(r,dict) or set(r)!={'app','owner','limit_minutes'} or any(not tok(r[k]) for k in ('app','owner')) or r['app'] in owners or type(r['limit_minutes']) is not int or not 1<=r['limit_minutes']<=20160:raise ValueError('invalid owner registry')
  owners[r['app']]=r
 for r in d['departures']:
  if not isinstance(r,dict) or set(r)!={'person','offboarding','record'} or any(not tok(r[k]) for k in ('person','record')) or r['person'] in leaves:raise ValueError('invalid departure record')
  leaves[r['person']]=(time(r['offboarding']),r['record'])
 for r in d['assignments']:
  if not isinstance(r,dict) or set(r)!={'person','app','grant','effect'} or any(not tok(r[k]) for k in ('person','app','grant')) or r['effect'] not in ('privileged','standard'):raise ValueError('invalid entitlement')
  key=r['person'],r['app'],r['grant']
  if key in inventory:raise ValueError('duplicate assignment')
  inventory[key]=r
 used=set();times=set()
 for r in d['receipts']:
  if not isinstance(r,dict) or set(r)!={'person','app','grant','receipt','observed','state'} or any(not tok(r[k]) for k in ('person','app','grant','receipt')) or r['receipt'] in used or r['state'] not in ('present','removed','unknown'):raise ValueError('invalid receipt')
  t=time(r['observed']);key=r['person'],r['app'],r['grant']
  if key not in inventory or t>now or (key,t) in times:raise ValueError('unmatched, future or simultaneous receipt')
  times.add((key,t));used.add(r['receipt']);proof[key].append((t,r['receipt'],r['state']))
 out=[]
 for (person,app,grant),r in sorted(inventory.items()):
  if person not in leaves:continue
  left,ref=leaves[person];owner=owners.get(app);due=left+timedelta(minutes=owner['limit_minutes']) if owner else None
  latest=max((x for x in proof[person,app,grant] if x[0]>=left),default=None)
  if now<left: state='scheduled_departure'
  elif latest and latest[2]=='removed':state='removed_after_deadline' if due and latest[0]>due else ('removal_observed' if due is None else 'removed_on_time')
  elif owner is None:state='no_owner_registered'
  elif due<now:state='overdue_present' if latest and latest[2]=='present' else 'overdue_evidence_missing'
  else:state='pending_present' if latest and latest[2]=='present' else 'pending_evidence'
  out.append({'grant':grant,'app':app,'person':person,'departure_ref':ref,'owner':owner['owner'] if owner else None,'priority':r['effect'],'deadline':due.isoformat() if due else None,'state':state,'receipt':latest[1] if latest else None})
 return {'work':sorted(out,key=lambda r:(r['priority']!='privileged',r['deadline'] or '',r['app'],r['person'],r['grant'])),'counts':dict(sorted(Counter(i['state'] for i in out).items()))}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='ExitHandoff | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(queue(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,OverflowError,RecursionError) as e:print('ExitHandoff:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
