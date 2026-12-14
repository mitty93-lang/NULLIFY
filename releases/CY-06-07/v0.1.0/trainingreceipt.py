import argparse,json,re,sys
from collections import Counter
from datetime import date
def review(d):
 if not isinstance(d,dict) or set(d)!={'as_of','roster','due','completions'}:raise ValueError('invalid evidence export')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 now=day(d['as_of']);r=d['roster'];due=d['due'];proof=d['completions']
 if not isinstance(r,dict) or set(r)!={'assignments','unscheduled','seats_remaining'} or any(not isinstance(x,dict) or len(x)>50000 for x in r.values()) or not isinstance(due,dict) or not isinstance(proof,list) or len(proof)>50000:raise ValueError('invalid roster, dates or completions')
 a=r['assignments'];u=r['unscheduled'];s=r['seats_remaining']
 if any(not tok(k) or type(v) is not int or v<0 for k,v in s.items()) or any(not tok(k) or not tok(v) or v not in s for k,v in a.items()) or any(not tok(k) or v not in ('capacity','no_availability') for k,v in u.items()) or a.keys()&u.keys() or s.keys()!=due.keys():raise ValueError('inconsistent roster or due dates')
 limits={k:day(v) for k,v in due.items()};assign={};seen=set();exceptions=[]
 for x in proof:
  if not isinstance(x,dict) or set(x)!={'id','person','session','completed','result'} or any(not tok(x[k]) for k in ('id','person','session')) or x['id'] in seen or x['result'] not in ('passed','attended','failed'):raise ValueError('invalid completion record')
  seen.add(x['id']);p=x['person'];k=x['session'];t=day(x['completed'])
  if t>now:raise ValueError('future completion')
  if a.get(p)!=k:
   exceptions.append({'record':x['id'],'reason':'different_session' if p in a else 'not_assigned'})
   continue
  if p in assign:raise ValueError('multiple result records for assigned person/session')
  assign[p]=(t,x)
 out=[]
 for p,k in sorted(a.items()):
  result=assign.get(p)
  if result is None:state='overdue' if limits[k]<now else 'pending'
  elif result[1]['result']!='passed':state='not_passed'
  else:state='passed_after_due' if result[0]>limits[k] else 'passed_on_time'
  out.append({'person':p,'session':k,'state':state,'result_id':result[1]['id'] if result else None})
 for p,k in sorted(u.items()):out.append({'person':p,'session':None,'state':'unscheduled_'+k,'result_id':None})
 return {'people':out,'counts':dict(sorted(Counter(x['state'] for x in out).items())),'out_of_roster_records':sorted(exceptions,key=lambda x:x['record'])}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='TrainingReceipt | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(review(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('TrainingReceipt:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
