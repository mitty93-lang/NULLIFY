# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',x):raise ValueError('invalid opaque identifier')
 return x
def ts(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(x)
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected '+k)
def roster(xs):
 if not isinstance(xs,list) or len(xs)>100:raise ValueError('invalid evidence list')
 s={label(x) for x in xs}
 if len(s)!=len(xs):raise ValueError('duplicate evidence reference')
 return s
def inspect(doc,asof):
 now=ts(asof);fields(doc,'incident tasks')
 incident=label(doc['incident']);tasks=doc['tasks']
 if not isinstance(tasks,list) or len(tasks)>20000:raise ValueError('invalid task limit')
 rows=[];seen=set();counts={s:0 for s in ('delivered','ready','needs_evidence','needs_approval')}
 for t in tasks:
  fields(t,'id audience owner deadline required_evidence evidence approval delivered_at')
  i,a,o=map(label,(t['id'],t['audience'],t['owner']));due=ts(t['deadline'])
  if i in seen:raise ValueError('duplicate notification task')
  seen.add(i);need=roster(t['required_evidence']);have=roster(t['evidence']);missing=sorted(need-have)
  ap=t['approval'];approved=None
  if ap is not None:
   fields(ap,'by when');label(ap['by']);approved=ts(ap['when'])
   if approved>now:raise ValueError('future approval')
  done=ts(t['delivered_at']) if t['delivered_at'] is not None else None
  if done is not None and (done>now or approved is None or approved>done or missing):raise ValueError('delivery lacks contemporaneous approval and required evidence')
  if done is not None:s='delivered'
  elif missing:s='needs_evidence'
  elif approved is None:s='needs_approval'
  else:s='ready'
  counts[s]+=1;late=(done if done is not None else now)>due
  rows.append(dict(id=i,audience=a,owner=o,deadline=t['deadline'],status=s,missing_evidence=missing,deadline_missed=late,delivered_at=t['delivered_at']))
 rows.sort(key=lambda x:(x['status']=='delivered',not x['deadline_missed'],x['deadline'],x['id']))
 return dict(incident=incident,as_of=asof,counts=counts,notifications=rows,overdue_undelivered=sum(row['deadline_missed'] and row['status']!='delivered' for row in rows))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check local notification handoff records against explicitly supplied deadlines');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-overdue',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(12000001)
  else:
   with open(a.source,'rb') as f:b=f.read(12000001)
  if len(b)>12000000:raise ValueError('input exceeds 12 MB')
  o=inspect(parse(b),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_overdue and o['overdue_undelivered']>0)
if __name__=='__main__':raise SystemExit(main())
