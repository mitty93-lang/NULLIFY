# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.-]{1,120}',x):raise ValueError('invalid opaque identifier')
 return x
def day(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(x)
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected '+k)
def bound(x,lo,hi):
 if type(x) is not int or not lo<=x<=hi:raise ValueError('invalid integer')
 return x
def review(d,asof):
 now=day(asof);fields(d,'workspaces memberships')
 if any(not isinstance(x,list) or len(x)>100000 for x in d.values()):raise ValueError('invalid collection limit')
 policies={};seen=set();out=[]
 for x in d['workspaces']:
  fields(x,'id max_guest_days pending_days');k=label(x['id'])
  if k in policies:raise ValueError('duplicate workspace')
  policies[k]=(bound(x['max_guest_days'],1,3650),bound(x['pending_days'],1,3650))
 for x in d['memberships']:
  fields(x,'workspace guest sponsor state invited activated expires')
  w=label(x['workspace']);g=label(x['guest']);s=x['sponsor'];st=x['state']
  if s is not None:label(s)
  inv=day(x['invited']);act=day(x['activated']) if x['activated'] is not None else None;end=day(x['expires']) if x['expires'] is not None else None
  if (w,g) in seen or st not in ('pending','active','revoked') or inv>now or (act and not inv<=act<=now) or (end and end<(act or inv)) or (st=='pending' and act):raise ValueError('invalid or duplicate membership')
  seen.add((w,g));p=policies.get(w);issues=[];policy_due=None
  if st!='revoked':
   if p is None:issues.append('workspace_not_listed')
   if s is None:issues.append('no_sponsor')
   if st=='pending' and p:
    policy_due=inv+dt.timedelta(days=p[1])
    if now>policy_due:issues.append('stale_invitation')
   if st=='active':
    if act is None:issues.append('activation_not_reported')
    if end is None:issues.append('expiry_not_reported')
    if act is not None and p:
     policy_due=act+dt.timedelta(days=p[0])
     if end and end>policy_due:issues.append('expiry_exceeds_policy')
    if (end and now>end) or (policy_due and now>policy_due):issues.append('access_expired')
  out.append(dict(workspace=w,guest=g,state=st,issues=issues,policy_due=policy_due.isoformat() if policy_due else None))
 out.sort(key=lambda x:(not x['issues'],x['workspace'],x['guest']))
 return dict(as_of=asof,memberships=out,needing_review=sum(bool(x['issues']) for x in out))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Review offline collaboration guest exports')
 p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-review',action='store_true');a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=review(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError,OverflowError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_review and o['needing_review']>0)
if __name__=='__main__':raise SystemExit(main())
