# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,160}',s):raise ValueError('invalid identifier')
 return s
def date(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(s)
def ids(a):
 if not isinstance(a,list) or len(a)>200:raise ValueError('invalid method list')
 b={token(x) for x in a}
 if len(a)!=len(b):raise ValueError('duplicate method')
 return b
def exact(a,fields):
 if not isinstance(a,dict) or set(a)!=set(fields.split()):raise ValueError('expected fields: '+fields)
def assess(doc,today):
 at=date(today);exact(doc,'policies people exceptions')
 if any(not isinstance(doc[x],list) or len(doc[x])>100000 for x in doc):raise ValueError('invalid list limits')
 config={};users={};excepts={};results=[];counts={x:0 for x in ('covered','exception','expired_exception','missing','inactive')}
 for row in doc['policies']:
  exact(row,'cohort methods minimum')
  g=token(row['cohort']);allowed=ids(row['methods']);m=row['minimum']
  if g in config or type(m) is not int or not 1<=m<=len(allowed):raise ValueError('invalid or duplicate cohort policy')
  config[g]=(allowed,m)
 for row in doc['people']:
  exact(row,'id cohort active enrolled')
  k=token(row['id']);g=token(row['cohort']); methods=ids(row['enrolled'])
  if k in users or g not in config or type(row['active']) is not bool:raise ValueError('duplicate person, invalid state or unknown cohort')
  users[k]=(g,row['active'],methods)
 for row in doc['exceptions']:
  exact(row,'person approved_by through')
  k=token(row['person']);token(row['approved_by']);date(row['through'])
  if k in excepts or k not in users:raise ValueError('duplicate or unmatched exception')
  excepts[k]=row
 for k,(g,active,enrolled) in users.items():
  methods,minimum=config[g]; accepted=sorted(methods&enrolled)
  ex=excepts.get(k)
  if not active:s='inactive'
  elif len(accepted)>=minimum:s='covered'
  elif ex:s='exception' if date(ex['through'])>=at else 'expired_exception'
  else:s='missing'
  counts[s]+=1
  results.append(dict(id=k,cohort=g,state=s,minimum=minimum,approved_enrollments=accepted,exception_through=ex['through'] if ex else None))
 order={'missing':0,'expired_exception':1,'exception':2,'covered':3,'inactive':4}
 results.sort(key=lambda r:(order[r['state']],r['cohort'],r['id']))
 return dict(as_of=today,counts=counts,people=results)
def parse(s):
 def pairs(x):
  o={}
  for k,v in x:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(s,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Reconcile exported authentication enrollment');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-gaps',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=assess(parse(raw),a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_gaps and (out['counts']['missing']+out['counts']['expired_exception'])>0)
if __name__=='__main__':raise SystemExit(main())
