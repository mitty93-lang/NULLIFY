# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
from fractions import Fraction
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',x):raise ValueError('invalid ID')
 return x
def day(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(x)
def fields(o,f):
 if not isinstance(o,dict) or set(o)!=set(f.split()):raise ValueError('expected '+f)
def num(x,lo,hi):
 if type(x) is not int or not lo<=x<=hi:raise ValueError('invalid integer')
 return x
def grade(d,asof):
 now=day(asof);fields(d,'criteria vendors evidence')
 for k,cap in [('criteria',1000),('vendors',10000),('evidence',100000)]:
  if not isinstance(d[k],list) or len(d[k])>cap:raise ValueError('invalid array '+k)
 if not d['criteria']:raise ValueError('at least one criterion required')
 if len(d['criteria'])*len(d['vendors'])>200000:raise ValueError('too many evaluations')
 weights={};vendors={};ev={}
 for x in d['criteria']:
  fields(x,'id weight max_age_days required')
  k=label(x['id'])
  if k in weights or type(x['required']) is not bool:raise ValueError('duplicate or invalid criterion')
  weights[k]=(num(x['weight'],1,1000),num(x['max_age_days'],0,3650),x['required'])
 for x in d['vendors']:
  fields(x,'id owner');k=label(x['id'])
  if k in vendors:raise ValueError('duplicate vendor')
  vendors[k]=label(x['owner'])
 for x in d['evidence']:
  fields(x,'vendor criterion observed score')
  k=label(x['vendor']),label(x['criterion']);date=day(x['observed'])
  if k in ev or k[0] not in vendors or k[1] not in weights or date>now:raise ValueError('invalid or duplicate evidence reference')
  ev[k]=(date,num(x['score'],0,100))
 rows=[];total=sum(x[0] for x in weights.values())
 for v in sorted(vendors):
  weighted=covered=0;missing=[];stale=[];required_gaps=[]
  for k,(w,m,required) in sorted(weights.items()):
   r=ev.get((v,k))
   if r is None:missing.append(k)
   elif (now-r[0]).days>m:stale.append(k)
   else:weighted+=r[1]*w;covered+=w;continue
   if required:required_gaps.append(k)
  rows.append(dict(vendor=v,owner=vendors[v],score_is_partial=covered!=total,score=float(round(Fraction(weighted,covered),2)) if covered else None,coverage_pct=float(round(Fraction(covered*100,total),2)),complete=covered==total,missing=missing,stale=stale,required_gaps=required_gaps))
 return dict(as_of=asof,vendors=rows,vendors_missing_required_evidence=sum(bool(x['required_gaps']) for x in rows))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Score supplied vendor evidence with explicit freshness coverage')
 p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-required-gaps',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  r=grade(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True));return int(a.fail_on_required_gaps and r['vendors_missing_required_evidence']>0)
if __name__=='__main__':raise SystemExit(main())
