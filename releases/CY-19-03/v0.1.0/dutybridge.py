import argparse,json,re,sys
from datetime import datetime,timedelta
from collections import defaultdict,Counter
def handoff(d):
 if not isinstance(d,dict) or set(d)!={'as_of','cases','coverage','receipts','accept_minutes'}:raise ValueError('invalid document')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def time(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)',s):raise ValueError('expected time with explicit offset')
  return datetime.fromisoformat(s.replace('Z','+00:00'))
 def arr(x,n=50000):
  if not isinstance(x,list) or len(x)>n:raise ValueError('invalid row limit')
  return x
 now=time(d['as_of']);limit=d['accept_minutes'];q=d['cases']
 if type(limit) is not int or not 1<=limit<=1440 or not isinstance(q,dict):raise ValueError('invalid cutoff or CaseFold result')
 routes=defaultdict(list);ids=set();keys={}
 for x in arr(d['coverage']):
  if not isinstance(x,dict) or set(x)!={'id','owner','team','start','end'} or any(not tok(x[k]) for k in ('id','owner','team')) or x['id'] in ids:raise ValueError('invalid or duplicate coverage block')
  ids.add(x['id']);a,b=time(x['start']),time(x['end'])
  if a>=b:raise ValueError('empty coverage')
  if a<=now<b:routes[x['owner']].append(x['team'])
 for x in arr(q.get('cases')):
  if not isinstance(x,dict) or not tok(x.get('case_id')) or x['case_id'] in keys or (x.get('owner') is not None and not tok(x['owner'])) or type(x.get('severity')) is not int or not 0<=x['severity']<=4:raise ValueError('invalid CaseFold summary')
  a,b=time(x.get('first')),time(x.get('last'))
  if a>b or b>now:raise ValueError('invalid case dates')
  keys[x['case_id']]=(x,a)
 rec={}
 for x in arr(d['receipts']):
  if not isinstance(x,dict) or set(x)!={'case','team','accepted'} or any(not tok(x[k]) for k in ('case','team')) or x['case'] not in keys or x['case'] in rec:raise ValueError('invalid or duplicate receipt')
  accepted=time(x['accepted'])
  if not keys[x['case']][1]<=accepted<=now:raise ValueError('receipt outside case history')
  rec[x['case']]=(x['team'],accepted)
 out=[]
 for k,(x,first) in sorted(keys.items()):
  possible=sorted(set(routes.get(x['owner'],[])));accept=rec.get(k);deadline=first+timedelta(minutes=limit)
  if not possible:state='no_current_coverage'
  elif len(possible)>1:state='overlapping_coverage'
  elif accept and accept[0]!=possible[0]:state='team_changed_since_acceptance'
  elif accept:state='accepted_late' if accept[1]>deadline else 'accepted'
  else:state='handoff_overdue' if now>deadline else 'awaiting_acceptance'
  out.append({'case':k,'severity':x['severity'],'current_team':possible[0] if len(possible)==1 else None,'accepted_team':accept[0] if accept else None,'accept_by':deadline.isoformat(),'state':state})
 rank={'no_current_coverage':0,'overlapping_coverage':1,'team_changed_since_acceptance':2,'handoff_overdue':3,'awaiting_acceptance':4,'accepted_late':5,'accepted':6}
 return {'handoffs':sorted(out,key=lambda r:(-r['severity'],rank[r['state']],r['case'])),'counts':dict(sorted(Counter(r['state'] for r in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='DutyBridge | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(handoff(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,OverflowError,RecursionError) as e:print('DutyBridge:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
