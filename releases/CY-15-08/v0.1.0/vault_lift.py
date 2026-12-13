# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def token(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,160}',x):raise ValueError('invalid identifier')
 return x
def h(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Fa-f0-9]{64}',x):raise ValueError('expected SHA-256 hex')
 return x.lower()
def exact(row,fields):
 if not isinstance(row,dict) or set(row)!=set(fields.split()):raise ValueError('expected fields: '+fields)
def gate(d):
 exact(d,'approved restored')
 if any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('approved','restored')):raise ValueError('invalid list limits')
 inventory={}; seen={}; nexts=collections.defaultdict(list)
 for r in d['approved']:
  exact(r,'id sha256 dependencies')
  k=token(r['id'])
  if k in inventory:raise ValueError('duplicate approved ID')
  ds=r['dependencies']
  if not isinstance(ds,list) or len(ds)>100:raise ValueError('invalid dependencies')
  deps=sorted(set(token(x) for x in ds))
  if len(deps)!=len(ds):raise ValueError('duplicate dependency')
  inventory[k]=(h(r['sha256']),deps)
 for r in d['restored']:
  exact(r,'id sha256 validation')
  k=token(r['id'])
  if k in seen:raise ValueError('duplicate restored ID')
  if r['validation'] not in ('passed','failed','pending'):raise ValueError('invalid validation state')
  seen[k]=(h(r['sha256']),r['validation'])
 indeg={k:len(p[1]) for k,p in inventory.items()}
 for k,(_,deps) in inventory.items():
  for v in deps:
   if v not in inventory:raise ValueError('unknown approved dependency: '+v)
   nexts[v].append(k)
 queue=collections.deque(sorted(k for k in inventory if indeg[k]==0))
 report={};ready=[]
 while queue:
  k=queue.popleft();expected,deps=inventory[k];r=seen.get(k)
  issue=[]
  if r is None:issue.append('missing_restore')
  else:
   if r[0]!=expected:issue.append('digest_mismatch')
   if r[1]!='passed':issue.append('validation_'+r[1])
  blocked=[x for x in deps if report[x]['issues']]
  if blocked:issue.append('blocked_dependency')
  report[k]=dict(id=k,issues=issue,blocked_by=blocked)
  if not issue:ready.append(k)
  for n in sorted(nexts[k]):
   indeg[n]-=1
   if indeg[n]==0:queue.append(n)
 if len(report)!=len(inventory):raise ValueError('dependency cycle in approved inventory')
 return dict(ready_in_dependency_order=ready,hold=[report[k] for k in sorted(report) if report[k]['issues']],unapproved_restores=sorted(seen.keys()-inventory.keys()))
def parse(b):
 def pairs(rows):
  o={}
  for k,v in rows:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(b,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check clean-room restores against approved inventory');p.add_argument('source');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:b=f.read(24000001)
  if len(b)>24000000:raise ValueError('input exceeds 24 MB')
  out=gate(parse(b))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(not a.report_only and bool(out['hold'] or out['unapproved_restores']))
if __name__=='__main__':raise SystemExit(main())
