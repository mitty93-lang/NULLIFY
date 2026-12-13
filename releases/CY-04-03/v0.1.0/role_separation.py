# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
from collections import defaultdict
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',x):raise ValueError('invalid opaque identifier')
 return x
def day(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(x)
def fields(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected fields '+f)
def assess(doc,asof):
 now=day(asof);fields(doc,'assignments rules exceptions')
 for k,n in [('assignments',100000),('rules',5000),('exceptions',100000)]:
  if not isinstance(doc[k],list) or len(doc[k])>n:raise ValueError('invalid collection size')
 rules={};by_role=defaultdict(list);assign=defaultdict(set);seen_pairs=set();exceptions={}
 for r in doc['rules']:
  fields(r,'id left_role right_role');i,a,b=map(label,(r['id'],r['left_role'],r['right_role']))
  pair=tuple(sorted((a,b)))
  if i in rules or a==b or pair in seen_pairs:raise ValueError('invalid or duplicate separation rule')
  rules[i]=(a,b);seen_pairs.add(pair);by_role[a].append((i,b));by_role[b].append((i,a))
 for r in doc['assignments']:
  fields(r,'principal scope role');k=(label(r['principal']),label(r['scope']));role=label(r['role'])
  if role in assign[k]:raise ValueError('duplicate role assignment')
  assign[k].add(role)
 for r in doc['exceptions']:
  fields(r,'principal scope rule_id through approved_by');k=(label(r['principal']),label(r['scope']),label(r['rule_id']))
  label(r['approved_by']);d=day(r['through'])
  if k in exceptions or k[:2] not in assign or k[2] not in rules:raise ValueError('invalid or duplicate exception')
  exceptions[k]=d
 out=[];seen=set();work=0
 for (sub,scope),role_set in assign.items():
  for role in role_set:
   for i,other in by_role[role]:
    work+=1
    if work>2000000:raise ValueError('role-rule join exceeds limit')
    if role>=other or other not in role_set:continue
    k=(sub,scope,i);seen.add(k);d=exceptions.get(k)
    s='approved_exception' if d and now<=d else ('expired_exception' if d else 'conflict')
    out.append(dict(principal=sub,scope=scope,rule_id=i,roles=[role,other],status=s,through=d.isoformat() if d else None))
 out.sort(key=lambda x:(x['status']=='approved_exception',x['scope'],x['principal'],x['rule_id']))
 orphan=[dict(principal=a,scope=b,rule_id=i) for a,b,i in sorted(exceptions.keys()-seen)]
 return dict(as_of=asof,findings=out,holds=sum(x['status']!='approved_exception' for x in out),unneeded_exceptions=orphan)
def parse(raw):
 def pairs(rows):
  o={}
  for k,v in rows:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Review offline separation-of-duties conflicts');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':data=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:data=f.read(16000001)
  if len(data)>16000000:raise ValueError('input exceeds 16 MB')
  out=assess(parse(data),a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(not a.report_only and out['holds']>0)
if __name__=='__main__':raise SystemExit(main())
