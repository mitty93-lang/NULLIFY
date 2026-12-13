# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',x):raise ValueError('invalid opaque identifier')
 return x
def timestamp(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(x)
def fields(r,s):
 if not isinstance(r,dict) or set(r)!=set(s.split()):raise ValueError('expected '+s)
def inspect(d,asof):
 now=timestamp(asof);fields(d,'assets observations')
 if any(not isinstance(x,list) or len(x)>100000 for x in d.values()):raise ValueError('invalid row count')
 inv={};latest={};ids=set();unmatched=[];out=[];suspicious={}
 for r in d['assets']:
  fields(r,'asset owner seal max_age_hours')
  k=label(r['asset']);u=label(r['owner']);s=label(r['seal']);m=r['max_age_hours']
  if k in inv or type(m) is not int or not 1<=m<=8760:raise ValueError('invalid or duplicate registered asset')
  inv[k]=(u,s,m)
 for r in d['observations']:
  fields(r,'id asset when seal condition')
  i=label(r['id']);k=label(r['asset']);t=timestamp(r['when']);s=label(r['seal']) if r['seal'] is not None else None;q=r['condition']
  if i in ids or t>now or q not in ('intact','broken','missing','unreadable') or (q in ('missing','unreadable') and s is not None) or (q=='intact' and s is None):raise ValueError('invalid or duplicate observation')
  ids.add(i)
  if k not in inv:unmatched.append(i);continue
  if q!='intact' or s!=inv[k][1]:suspicious[k]=suspicious.get(k,0)+1
  p=latest.get(k)
  if p is None or t>p[0]:latest[k]=(t,[(i,s,q)])
  elif t==p[0]:p[1].append((i,s,q))
 for k,(owner,seal,age) in sorted(inv.items()):
  row=latest.get(k);issues=[]
  if not row:issues.append('no_observation')
  else:
   when,obs=row
   if now-when>dt.timedelta(hours=age):issues.append('inspection_stale')
   if len({(a,b) for _,a,b in obs})>1:issues.append('conflicting_latest_observations')
   for q in ('broken','missing','unreadable'):
    if any(state==q for _,_,state in obs):issues.append('seal_'+q)
   if any(s is not None and s!=seal for _,s,_ in obs):issues.append('seal_identifier_mismatch')
  out.append(dict(asset=k,owner=owner,issues=issues,concerning_observations_in_export=suspicious.get(k,0),last_observation=row[0].isoformat().replace('+00:00','Z') if row else None,observation_ids=sorted(i for i,_,_ in row[1]) if row else []))
 out.sort(key=lambda x:(not x['issues'],x['asset']))
 return dict(as_of=asof,assets=out,assets_with_issues=sum(bool(x['issues']) for x in out),unmatched_observations=sorted(unmatched))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check exported physical seal inspections against an asset register')
 p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true');p.add_argument('--as-of',required=True)
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=inspect(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_issues and bool(o['assets_with_issues'] or o['unmatched_observations']))
if __name__=='__main__':raise SystemExit(main())
