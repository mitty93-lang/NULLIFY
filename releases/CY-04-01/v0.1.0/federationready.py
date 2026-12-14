import argparse,json,re,sys
from datetime import date
from collections import Counter
def readiness(d):
 if not isinstance(d,dict) or set(d)!={'as_of','max_age_days','plan','checks'}:raise ValueError('invalid cutover evidence')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO dates')
  return date.fromisoformat(s)
 now=day(d['as_of']);age=d['max_age_days'];plan={};tests={}
 if type(age) is not int or not 0<=age<=365 or any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('plan','checks')):raise ValueError('invalid export limits')
 for x in d['plan']:
  if not isinstance(x,dict) or set(x)!={'app','owner','revision','cohorts','recovery_required'} or any(not tok(x[k]) for k in ('app','owner','revision')) or x['app'] in plan or type(x['recovery_required']) is not bool or not isinstance(x['cohorts'],list) or not 1<=len(x['cohorts'])<=300 or any(not tok(z) or z=='recovery' for z in x['cohorts']) or len(set(x['cohorts']))!=len(x['cohorts']):raise ValueError('invalid application cutover row')
  plan[x['app']]=x
 seen=set();days_seen=set()
 for x in d['checks']:
  if not isinstance(x,dict) or set(x)!={'app','cohort','revision','observed','result','receipt'} or any(not tok(x[k]) for k in ('app','cohort','revision','receipt')) or x['receipt'] in seen or x['app'] not in plan or x['result'] not in ('passed','failed','not_run'):raise ValueError('invalid or duplicate check')
  seen.add(x['receipt']);p=plan[x['app']];k=x['app'],x['cohort'],x['revision'];t=day(x['observed'])
  if t>now or (x['cohort'] not in p['cohorts'] and not (x['cohort']=='recovery' and p['recovery_required'])):raise ValueError('future or unplanned check')
  if (k,t) in days_seen:raise ValueError('ambiguous same-day check')
  days_seen.add((k,t));previous=tests.get(k)
  if previous is None or t>previous[0]:tests[k]=(t,x)
 out=[]
 for app,x in sorted(plan.items()):
  need=sorted(x['cohorts']+(['recovery'] if x['recovery_required'] else []));q=[]
  for k in need:
   r=tests.get((app,k,x['revision']))
   if r is None:status='no_current_revision_evidence'
   elif (now-r[0]).days>age:status='stale'
   else:status=r[1]['result']
   q.append({'cohort':k,'status':status,'receipt':r[1]['receipt'] if r else None})
  out.append({'app':app,'owner':x['owner'],'revision':x['revision'],'status':'qualified_record' if all(r['status']=='passed' for r in q) else 'needs_review','evidence':q})
 return {'applications':out,'counts':dict(sorted(Counter(x['status'] for x in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='FederationReady | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(readiness(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('FederationReady:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
