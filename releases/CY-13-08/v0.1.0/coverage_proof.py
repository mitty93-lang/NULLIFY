# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(v):
 if not isinstance(v,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',v):raise ValueError('invalid identifier')
 return v
def day(v):
 if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',v):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(v)
def fields(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected fields '+f)
def prepare(doc,asof):
 now=day(asof);fields(doc,'requirements receipts')
 if any(not isinstance(a,list) or len(a)>100000 for a in doc.values()):raise ValueError('invalid list limit')
 req={};best={};seen=set();extra=set()
 for r in doc['requirements']:
  fields(r,'asset control owner max_age_days')
  k=ident(r['asset']),ident(r['control']);owner=ident(r['owner']);age=r['max_age_days']
  if k in req or type(age) is not int or not 0<=age<=3650:raise ValueError('duplicate requirement or invalid freshness')
  req[k]=(owner,age)
 for r in doc['receipts']:
  fields(r,'id asset control observed result sha256')
  i=ident(r['id']);k=ident(r['asset']),ident(r['control']);when=day(r['observed']);status=r['result'];h=r['sha256']
  if i in seen or when>now or status not in ('pass','fail','not_run') or not isinstance(h,str) or not re.fullmatch(r'[a-fA-F0-9]{64}',h):raise ValueError('invalid or duplicate receipt')
  seen.add(i)
  if k not in req:extra.add(i);continue
  p=best.get(k)
  if p is None or when>p[0]:best[k]=(when,[(i,status,h.lower())])
  elif when==p[0]:p[1].append((i,status,h.lower()))
 rows=[];counts={s:0 for s in ('covered','missing','stale','failed','not_run','conflicting')}
 for k,(owner,max_age) in req.items():
  x=best.get(k);age=(now-x[0]).days if x else None
  if x is None:s='missing'
  elif age>max_age:s='stale'
  elif len({(r[1],r[2]) for r in x[1]})>1:s='conflicting'
  elif x[1][0][1]=='pass':s='covered'
  elif x[1][0][1]=='fail':s='failed'
  else:s='not_run'
  counts[s]+=1
  rows.append(dict(asset=k[0],control=k[1],owner=owner,status=s,last_observed=x[0].isoformat() if x else None,receipt_ids=sorted(r[0] for r in x[1]) if x else []))
 rows.sort(key=lambda r:(r['status']=='covered',r['asset'],r['control']))
 return dict(as_of=asof,coverage=rows,counts=counts,unscoped_receipts=sorted(extra))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check offline security control validation coverage');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-gaps',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  o=prepare(parse(raw),a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_gaps and (bool(o['unscoped_receipts']) or o['counts']['covered']!=len(o['coverage'])))
if __name__=='__main__':raise SystemExit(main())
