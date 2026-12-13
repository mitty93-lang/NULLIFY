# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/+~-]{1,160}',s):raise ValueError('invalid identifier')
 return s
def day(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(s)
def fields(x,n):
 if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError('expected '+n)
def inspect(d,asof):
 at=day(asof);fields(d,'roots components thresholds')
 fields(d['thresholds'],'release_age_days support_warning_days')
 a=d['thresholds']['release_age_days'];w=d['thresholds']['support_warning_days']
 if any(type(x) is not int or not 0<=x<=3650 for x in (a,w)):raise ValueError('invalid thresholds')
 roots=d['roots'];cs=d['components']
 if not isinstance(roots,list) or not 1<=len(roots)<=100 or not isinstance(cs,list) or len(cs)>20000:raise ValueError('invalid roots or components limit')
 roots=list(map(label,roots));idx={};n=0
 if len(set(roots))!=len(roots):raise ValueError('duplicate roots')
 for c in cs:
  fields(c,'id depends_on status observed_release support_through')
  k=label(c['id']);s=c['status'];r=day(c['observed_release']) if c['observed_release'] is not None else None;e=day(c['support_through']) if c['support_through'] is not None else None
  dep=c['depends_on']
  if k in idx or s not in ('maintained','archived','unknown') or (r and r>at) or not isinstance(dep,list) or len(dep)>500:raise ValueError('invalid or duplicate component')
  deps=sorted(set(map(label,dep)))
  if len(deps)!=len(dep):raise ValueError('duplicate dependency')
  n+=len(deps)
  if n>100000:raise ValueError('too many dependencies')
  issues=[]
  if s=='archived':issues.append('archived')
  elif s=='unknown':issues.append('unknown_maintenance')
  if r is None:issues.append('unknown_release_date')
  elif (at-r).days>a:issues.append('release_age_exceeded')
  if e is None:issues.append('unknown_support_end')
  elif e<at:issues.append('support_ended')
  elif (e-at).days<=w:issues.append('support_ends_soon')
  idx[k]=(deps,issues)
 if not set(roots)<=idx.keys() or any(not set(dep)<=idx.keys() for dep,_ in idx.values()):raise ValueError('missing root or dependency')
 out=[];seen_all=set()
 for root in sorted(roots):
  paths={root:None};q=collections.deque([root])
  while q:
   k=q.popleft()
   for x in idx[k][0]:
    if x not in paths:paths[x]=k;q.append(x)
  seen_all.update(paths)
  for k in sorted(paths):
   if not idx[k][1]:continue
   p=[k]
   while paths[p[-1]] is not None:p.append(paths[p[-1]])
   if len(p)>500 or len(out)>=50000:raise ValueError('report scope too large; split roots')
   out.append(dict(root=root,component=k,shortest_path=p[::-1],issues=idx[k][1]))
 return dict(as_of=asof,findings=out,unreachable_components=sorted(idx.keys()-seen_all))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Assess maintenance health of local dependency snapshots')
 p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-findings',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=inspect(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_findings and bool(o['findings']))
if __name__=='__main__':raise SystemExit(main())
