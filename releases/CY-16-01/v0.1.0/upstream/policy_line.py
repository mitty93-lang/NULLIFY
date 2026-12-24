# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',x):raise ValueError('invalid identifier')
 return x
def day(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(s)
def exact(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected fields '+f)
def evaluate(x,asof):
 at=day(asof);exact(x,'policies controls')
 if any(not isinstance(v,list) or len(v)>30000 for v in x.values()):raise ValueError('maximum 30000 rows per array')
 controls={};policy_ids=set();rows=[]
 for c in x['controls']:
  exact(c,'id state owner')
  k=ident(c['id']); state=c['state'];owner=c['owner']
  if k in controls or state not in ('active','retired'):raise ValueError('duplicate or invalid control')
  if owner is not None:ident(owner)
  controls[k]=c
 used=set();counts={}
 for p in x['policies']:
  exact(p,'id owner next_review controls')
  k=ident(p['id']);due=day(p['next_review']);owner=p['owner']
  if k in policy_ids:raise ValueError('duplicate policy')
  if owner is not None:ident(owner)
  policy_ids.add(k);ids=p['controls']
  if not isinstance(ids,list) or len(ids)>500:raise ValueError('invalid policy control references')
  ref=set(map(ident,ids))
  if len(ref)!=len(ids):raise ValueError('duplicate reference')
  used|=ref&controls.keys()
  missing=sorted(ref-controls.keys());retired=sorted(v for v in ref&controls.keys() if controls[v]['state']=='retired')
  unowned=sorted(v for v in ref&controls.keys() if controls[v]['state']=='active' and controls[v]['owner'] is None)
  issues=[]
  if owner is None:issues.append('policy_owner_missing')
  if due<at:issues.append('review_overdue')
  if not ref:issues.append('no_control_links')
  if missing:issues.append('unknown_controls')
  if retired:issues.append('retired_controls')
  if unowned:issues.append('unowned_controls')
  for i in issues:counts[i]=counts.get(i,0)+1
  rows.append(dict(id=k,owner=owner,next_review=p['next_review'],issues=issues,unknown=missing,retired=retired,unowned=unowned))
 rows.sort(key=lambda y:(not y['issues'],y['next_review'],y['id']))
 return dict(as_of=asof,policies=rows,issue_counts=counts,unassigned_active_controls=sorted(k for k,c in controls.items() if c['state']=='active' and k not in used))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check policy and control ownership and review readiness')
 p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  out=evaluate(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_issues and bool(out['issue_counts'] or out['unassigned_active_controls']))
if __name__=='__main__':raise SystemExit(main())
