import argparse,json,re,sys
from datetime import datetime,timedelta
from collections import Counter,defaultdict
PHASE=('received','acknowledged','triaged','resolved','disclosure_reviewed')
def reconcile(d):
 if not isinstance(d,dict) or set(d)!={'as_of','ack_hours','triage_hours','cases','events'}:raise ValueError('invalid export')
 def key(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def time(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC seconds')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 today=time(d['as_of']);a,t=(d[k] for k in ('ack_hours','triage_hours'))
 if any(type(x) is not int or not 1<=x<=8760 for x in (a,t)) or any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('cases','events')):raise ValueError('invalid deadlines or lists')
 cases={};seen=set();by=defaultdict(list)
 for x in d['cases']:
  if not isinstance(x,dict) or set(x)!={'case','owner','product'} or any(not key(v) for v in x.values()) or x['case'] in cases:raise ValueError('invalid or duplicate case')
  cases[x['case']]=x
 for x in d['events']:
  if not isinstance(x,dict) or set(x)!={'event','case','time','phase'} or not key(x['event']) or x['event'] in seen or not key(x['case']) or x['case'] not in cases or x['phase'] not in PHASE:raise ValueError('invalid, duplicate or unknown event')
  when=time(x['time'])
  if when>today:raise ValueError('event occurs after report time')
  seen.add(x['event']);by[x['case']].append((when,x['event'],x['phase']))
 out=[]
 for k,x in sorted(cases.items()):
  good=[];issues=[];last=None
  for when,event,phase in sorted(by[k]):
   if last==when:raise ValueError('ambiguous same-time case events')
   last=when
   if len(good)==len(PHASE) or phase!=PHASE[len(good)]:issues.append(event)
   else:good.append((when,phase))
  due={}
  if good:
   for j,h in ((1,a),(2,t)):
    deadline=good[0][0]+timedelta(hours=h);end=good[j][0] if len(good)>j else None
    state=('completed_late' if end>deadline else 'completed_on_time') if end else ('overdue' if today>deadline else 'pending')
    due[PHASE[j]]={'deadline':deadline.isoformat(),'outcome':state}
  out.append({'case':k,'owner':x['owner'],'product':x['product'],'stage':good[-1][1] if good else None,'next':PHASE[len(good)] if len(good)<len(PHASE) else None,'deadlines':due,'unaccepted_events':issues})
 return {'cases':out,'deadline_counts':dict(sorted(Counter(x['outcome'] for r in out for x in r['deadlines'].values()).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='DisclosureClock | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(reconcile(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,OverflowError,RecursionError) as e:print('DisclosureClock:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
