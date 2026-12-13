# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
OPS=('read','write','ddl')
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,150}',x):raise ValueError('invalid metadata label')
 return x
def exact(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected fields '+f)
def stamp(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(s).date().isoformat()
def whole(v,high):
 if type(v) is not int or not 0<=v<=high:raise ValueError('invalid nonnegative integer')
 return v
def inspect(d):
 exact(d,'budgets events')
 if any(not isinstance(x,list) or len(x)>100000 for x in d.values()):raise ValueError('invalid collection limit')
 p={};summary={};ids=set()
 for x in d['budgets']:
  exact(x,'actor resource operation max_actions max_rows')
  k=(ident(x['actor']),ident(x['resource']),x['operation'])
  if k[2] not in OPS or k in p:raise ValueError('invalid or duplicate budget')
  p[k]=(whole(x['max_actions'],100000),whole(x['max_rows'],10**15))
 for x in d['events']:
  exact(x,'id when actor resource operation outcome rows')
  i=ident(x['id']);when=stamp(x['when']);k=(ident(x['actor']),ident(x['resource']),x['operation']);rows=whole(x['rows'],10**9)
  outcome=x['outcome']
  if i in ids or k[2] not in OPS or outcome not in ('allowed','denied') or (outcome=='denied' and rows):raise ValueError('duplicate event or invalid operation/outcome')
  ids.add(i);a=summary.setdefault((when,k),[0,0,0])
  if outcome=='allowed':a[0]+=1;a[1]+=rows
  else:a[2]+=1
 out=[];tot=collections.Counter()
 for (day,k),(a,r,denied) in sorted(summary.items()):
  maxval=p.get(k);issues=[]
  if maxval is None:issues.append('no_budget')
  else:
   if a>maxval[0]:issues.append('action_budget_exceeded')
   if r>maxval[1]:issues.append('row_budget_exceeded')
  if denied:issues.append('denied_activity')
  tot.update(issues)
  out.append(dict(day=day,actor=k[0],resource=k[1],operation=k[2],allowed_actions=a,rows=r,denied_actions=denied,issues=issues))
 return dict(daily_activity=out,issue_counts=dict(tot))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Compare redacted database activity with local daily guardrails')
 p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  o=inspect(parse(raw))
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_issues and bool(o['issue_counts']))
if __name__=='__main__':raise SystemExit(main())
