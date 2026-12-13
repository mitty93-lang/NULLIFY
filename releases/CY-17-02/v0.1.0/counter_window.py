# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
from collections import defaultdict
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def tag(v):
 if not isinstance(v,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,120}',v):raise ValueError('expected opaque monitor ID')
 return v
def stamp(v):
 if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',v):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(v)
def fields(v,f):
 if not isinstance(v,dict) or set(v)!=set(f.split()):raise ValueError('expected '+f)
def integer(v,lo,hi):
 if type(v) is not int or not lo<=v<=hi:raise ValueError('integer out of range')
 return v
def audit(d):
 fields(d,'monitors samples')
 if any(not isinstance(v,list) or len(v)>100000 for v in d.values()):raise ValueError('invalid collection size')
 policy={};obs=defaultdict(dict);unknown=set();out=[]
 for x in d['monitors']:
  fields(x,'id max_gap_seconds max_drop_basis_points max_errors');i=tag(x['id'])
  if i in policy:raise ValueError('duplicate monitor')
  policy[i]=(integer(x['max_gap_seconds'],1,86400),integer(x['max_drop_basis_points'],0,10000),integer(x['max_errors'],0,10**12))
 for x in d['samples']:
  fields(x,'monitor_id when received dropped errors');i=tag(x['monitor_id']);t=stamp(x['when'])
  if t in obs[i]:raise ValueError('duplicate monitor/time')
  obs[i][t]=tuple(integer(x[k],0,2**64-1) for k in ('received','dropped','errors'))
  if i not in policy:unknown.add(i)
 missing=[]
 for i,(gap,loss,errors) in sorted(policy.items()):
  rows=sorted(obs[i].items())
  if len(rows)<2:missing.append(i)
  for (before,a),(after,b) in zip(rows,rows[1:]):
   sec=int((after-before).total_seconds());delta=[y-x for x,y in zip(a,b)]
   issues=[]
   if sec>gap:issues.append('sample_gap')
   if min(delta)<0:issues.append('counter_reset')
   recv=drop=err=None
   if not issues:
    recv,drop,err=delta
    if (recv+drop) and drop*10000>(recv+drop)*loss:issues.append('drop_budget_exceeded')
    if err>errors:issues.append('error_budget_exceeded')
   out.append(dict(monitor=i,start=before.isoformat().replace('+00:00','Z'),end=after.isoformat().replace('+00:00','Z'),received=recv,dropped=drop,errors=err,issues=issues))
 return dict(intervals=out,monitors_without_two_samples=missing,unlisted_monitor_ids=sorted(unknown),intervals_with_issues=sum(bool(r['issues']) for r in out))
def parse(b):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(b,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Audit offline industrial monitoring counter snapshots');p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=audit(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_issues and bool(o['monitors_without_two_samples'] or o['unlisted_monitor_ids'] or o['intervals_with_issues']))
if __name__=='__main__':raise SystemExit(main())
