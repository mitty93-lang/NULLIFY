# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@-]{1,120}',s):raise ValueError('invalid label')
 return s
def pieces(s):
 if not isinstance(s,str) or not 1<=len(s)<=500:raise ValueError('invalid relative path')
 ret=s.split('/')
 if any(not re.fullmatch(r'[a-zA-Z0-9_.@-]{1,120}',x) or x in ('.','..') for x in ret):raise ValueError('invalid path segment')
 return ret
def exact(d,s):
 if not isinstance(d,dict) or set(d)!=set(s.split()):raise ValueError('expected fields '+s)
def audit(d):
 exact(d,'revision author changes rules approvals')
 rev,author=map(label,(d['revision'],d['author']))
 for k,n in [('changes',20000),('rules',10000),('approvals',20000)]:
  if not isinstance(d[k],list) or len(d[k])>n:raise ValueError('invalid '+k+' limit')
 policy={};required={};eligible={};ignored=0
 for x in d['rules']:
  exact(x,'prefix team approvals');p=x['prefix'];team=label(x['team']);n=x['approvals']
  k=tuple(pieces(p))
  if k in policy or type(n) is not int or not 1<=n<=20:raise ValueError('invalid or duplicate rule')
  policy[k]=(team,n)
 seen=set();unmapped=[]
 for p in d['changes']:
  x=tuple(pieces(p))
  if p in seen:raise ValueError('duplicate change path')
  seen.add(p)
  matched=None
  for j in range(len(x),0,-1):
   if x[:j] in policy:matched=policy[x[:j]];break
  if not matched:unmapped.append(p);continue
  team,n=matched
  count,old=required.get(team,(0,0));required[team]=(count+1,max(n,old))
 for x in d['approvals']:
  exact(x,'revision team reviewer')
  this,team,who=map(label,(x['revision'],x['team'],x['reviewer']))
  if this!=rev or who==author or team not in required:ignored+=1;continue
  eligible.setdefault(team,set()).add(who)
 rows=[]
 for team,(n,min_count) in sorted(required.items()):
  approve=len(eligible.get(team,()))
  rows.append(dict(team=team,matched_changes=n,needed=min_count,recorded=approve,satisfied=approve>=min_count))
 return dict(revision=rev,unmapped=sorted(unmapped),ignored_approval_records=ignored,teams=rows,ready=bool(seen) and not unmapped and all(x['satisfied'] for x in rows))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check independent review on sensitive changed paths');p.add_argument('source');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(12000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(12000001)
  if len(raw)>12000000:raise ValueError('input exceeds 12 MB')
  o=audit(parse(raw))
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not a.report_only and not o['ready'])
if __name__=='__main__':raise SystemExit(main())
