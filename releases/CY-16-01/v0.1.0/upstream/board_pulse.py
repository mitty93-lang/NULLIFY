# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
from fractions import Fraction
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',s):raise ValueError('invalid label')
 return s
def exact(d,f):
 if not isinstance(d,dict) or set(d)!=set(f.split()):raise ValueError('expected fields '+f)
def calc(d):
 exact(d,'current previous definitions measurements');current,previous=map(ident,(d['current'],d['previous']))
 if current==previous:raise ValueError('periods must differ')
 for name,maxval in [('definitions',10000),('measurements',20000)]:
  if not isinstance(d[name],list) or len(d[name])>maxval:raise ValueError('invalid '+name+' limit')
 defs={};meas={}
 for row in d['definitions']:
  exact(row,'id owner direction target_basis_points')
  k=ident(row['id']);ident(row['owner']);dr=row['direction'];t=row['target_basis_points']
  if k in defs or dr not in ('at_least','at_most') or type(t) is not int or not 0<=t<=10000:raise ValueError('invalid or duplicate metric')
  defs[k]=row
 for x in d['measurements']:
  exact(x,'id period numerator denominator')
  k=ident(x['id']),ident(x['period']);n=x['numerator'];q=x['denominator']
  if k in meas or k[0] not in defs or k[1] not in (current,previous) or any(type(v) is not int for v in (n,q)) or not 0<=n<=q<=10**12:raise ValueError('invalid measurement or unknown metric/period')
  meas[k]=(n,q)
 def share(val):
  return Fraction(val[0]*10000,val[1]) if val is not None and val[1]>0 else None
 rows=[];tot={x:0 for x in ('met','missed','missing','zero_denominator')}
 for k,v in defs.items():
  now=meas.get((k,current));old=meas.get((k,previous));a=share(now);b=share(old);t=v['target_basis_points']
  if now is None:s='missing'
  elif a is None:s='zero_denominator'
  else:s='met' if (a>=t if v['direction']=='at_least' else a<=t) else 'missed'
  diff=a-b if a is not None and b is not None else None
  tot[s]+=1
  rows.append(dict(id=k,owner=v['owner'],status=s,direction=v['direction'],target_basis_points=t,current_counts=now,previous_counts=old,current_basis_points=round(a,2) if a is not None else None,previous_basis_points=round(b,2) if b is not None else None,change_basis_points=round(diff,2) if diff is not None else None))
 rows.sort(key=lambda r:(r['status']=='met',r['id']))
 for r in rows:
  for k in ('current_basis_points','previous_basis_points','change_basis_points'):
   if r[k] is not None:r[k]=float(r[k])
 return dict(current=current,previous=previous,metrics=rows,counts=tot)
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Build a board cyber scorecard from local two-period metrics');p.add_argument('source');p.add_argument('--fail-on-gaps',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(12000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(12000001)
  if len(raw)>12000000:raise ValueError('input exceeds 12 MB')
  o=calc(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_gaps and o['counts']['met']!=len(o['metrics']))
if __name__=='__main__':raise SystemExit(main())
