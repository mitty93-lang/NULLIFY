# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
USES=('signature','key_establishment','symmetric','hash')
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',s):raise ValueError('invalid identifier')
 return s
def day(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected date YYYY-MM-DD')
 return dt.date.fromisoformat(s)
def plan(doc,asof):
 now=day(asof)
 if not isinstance(doc,dict) or set(doc)!={'rules','assets'}:raise ValueError('invalid input fields')
 rules=doc['rules']; assets=doc['assets']
 if not isinstance(rules,list) or not 1<=len(rules)<=5000 or not isinstance(assets,list) or len(assets)>50000:raise ValueError('invalid rule or asset count')
 idx={}
 for r in rules:
  if not isinstance(r,dict) or set(r)!={'use','algorithm','replacement','deadline'}:raise ValueError('invalid rule')
  u=r['use']
  if u not in USES:raise ValueError('invalid use')
  k=(u,ident(r['algorithm']))
  if k in idx:raise ValueError('duplicate rule')
  if r['replacement'] is not None and (ident(r['replacement'])==k[1] or r['deadline'] is None):raise ValueError('transition requires a different algorithm and date')
  if r['replacement'] is None and r['deadline'] is not None:raise ValueError('accepted algorithm must have no deadline')
  if r['deadline'] is not None:day(r['deadline'])
  idx[k]=r
 for (use,alg),r in idx.items():
  target=r['replacement']
  if target is not None and ((use,target) not in idx or idx[(use,target)]['replacement'] is not None):raise ValueError('replacement must have an accepting rule for same use')
 ranked=[]; counts={s:0 for s in ('accepted','unmapped','planned','blocked','overdue')}
 seen=set()
 for r in assets:
  if not isinstance(r,dict) or set(r)!={'id','owner','use','algorithm','supported','criticality'}:raise ValueError('invalid asset')
  a=ident(r['id']);ident(r['owner'])
  if a in seen:raise ValueError('duplicate asset ID')
  seen.add(a)
  u=r['use'];alg=ident(r['algorithm']);critical=r['criticality']
  if u not in USES or type(critical) is not int or not 1<=critical<=5:raise ValueError('invalid use or criticality')
  current=r['supported']
  if not isinstance(current,list) or len(current)>200:raise ValueError('invalid supported list')
  s={ident(x) for x in current}
  policy=idx.get((u,alg));dest=policy['replacement'] if policy else None;due=policy['deadline'] if policy else None
  supported=dest in s if dest else None
  if policy is None: status='unmapped'
  elif dest is None:status='accepted'
  elif day(due)<now:status='overdue'
  elif not supported:status='blocked'
  else:status='planned'
  counts[status]+=1
  ranked.append(dict(id=a,owner=r['owner'],use=u,algorithm=alg,criticality=critical,status=status,replacement=dest,deadline=due,replacement_supported=supported))
 order={'overdue':0,'blocked':1,'unmapped':2,'planned':3,'accepted':4}
 ranked.sort(key=lambda x:(order[x['status']],x['criticality'],x['deadline'] or '9999-12-31',x['id']))
 return dict(as_of=asof,counts=counts,assets=ranked)
def parse(raw):
 def pairs(items):
  o={}
  for k,v in items:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Plan crypto migrations from supplied inventory and policy');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f: raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  out=plan(parse(raw),a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_issues and any(out['counts'][x] for x in ('overdue','blocked','unmapped')))
if __name__=='__main__':raise SystemExit(main())
