# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
RULES=('require_admin_mfa','disable_guest_links','require_audit_export')
FIELDS=('admin_mfa','guest_links','audit_export')
def ids(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',s):raise ValueError('invalid label')
 return s
def day(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(s)
def exact(d,keys):
 if not isinstance(d,dict) or set(d)!=set(keys):raise ValueError('invalid fields')
def inspect(d,asof):
 at=day(asof);exact(d,('tenants','snapshots','profiles'))
 if any(not isinstance(x,list) or len(x)>50000 for x in d.values()):raise ValueError('invalid array/limit')
 pol={};ts={};snap={}
 for x in d['profiles']:
  exact(x,('id','max_age_days',*RULES));k=ids(x['id']);age=x['max_age_days']
  if k in pol or type(age) is not int or not 0<=age<=3650 or any(type(x[f]) is not bool for f in RULES):raise ValueError('invalid or duplicate profile')
  pol[k]=x
 for x in d['tenants']:
  exact(x,('id','owner','profile'));k=ids(x['id']);ids(x['owner']);p=ids(x['profile'])
  if k in ts or p not in pol:raise ValueError('duplicate tenant or absent profile')
  ts[k]=x
 for x in d['snapshots']:
  exact(x,('tenant','observed',*FIELDS));k=ids(x['tenant']);when=day(x['observed'])
  if k in snap or when>at or any(v is not None and type(v) is not bool for v in (x[f] for f in FIELDS)):raise ValueError('invalid or duplicate snapshot')
  snap[k]=(when,x)
 counts={s:0 for s in ('ready','stale','missing','review')};out=[]
 for k,t in ts.items():
  p=pol[t['profile']];s=snap.get(k);status='ready';issues=[];unknown=[]
  if s is None:status='missing'
  elif (at-s[0]).days>p['max_age_days']:status='stale'
  else:
   for rule,field,expected in zip(RULES,FIELDS,(True,False,True)):
    if not p[rule]:continue
    val=s[1][field]
    if val is None:unknown.append(field)
    elif val!=expected:issues.append(rule)
   if issues or unknown:status='review'
  counts[status]+=1
  out.append(dict(tenant=k,owner=t['owner'],status=status,policy_issues=issues,unknown_fields=unknown,observed=s[1]['observed'] if s else None))
 out.sort(key=lambda x:(x['status']=='ready',x['tenant']))
 return dict(as_of=asof,tenants=out,counts=counts,unknown_tenant_snapshots=sorted(snap.keys()-ts.keys()))
def parse(raw):
 def pairs(xs):
  d={}
  for k,v in xs:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check SaaS tenant configuration exports against local posture policies')
 p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  o=inspect(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_issues and (bool(o['unknown_tenant_snapshots']) or o['counts']['ready']!=len(o['tenants'])))
if __name__=='__main__':raise SystemExit(main())
