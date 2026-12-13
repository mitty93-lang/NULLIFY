# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
LEVELS=('public','internal','confidential','restricted')
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',x):raise ValueError('invalid opaque ID')
 return x
def date(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(x)
def fields(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected '+f)
def assess(d,asof):
 now=date(asof);fields(d,'routes transfers exceptions')
 if any(not isinstance(v,list) or len(v)>100000 for v in d.values()):raise ValueError('invalid array limit')
 routes={};rows={};exceptions={};out=[]
 for r in d['routes']:
  fields(r,'destination channel max_classification')
  k=label(r['destination']),label(r['channel']);l=r['max_classification']
  if k in routes or l not in LEVELS:raise ValueError('invalid or duplicate route')
  routes[k]=LEVELS.index(l)
 for r in d['transfers']:
  fields(r,'id destination channel classification')
  i=label(r['id']);k=label(r['destination']),label(r['channel']);l=r['classification']
  if i in rows or l not in LEVELS:raise ValueError('invalid or duplicate transfer')
  rows[i]=(k,l)
 for r in d['exceptions']:
  fields(r,'transfer destination channel classification through approved_by')
  i=label(r['transfer']);k=label(r['destination']),label(r['channel']);l=r['classification'];h=label(r['approved_by']);through=date(r['through'])
  if i not in rows or i in exceptions or rows[i]!=(k,l) or k not in routes:raise ValueError('invalid, unmatched or duplicate exact exception')
  exceptions[i]=(through,h)
 for i,(k,l) in sorted(rows.items()):
  e=exceptions.get(i)
  if k not in routes:s='unknown_route'
  elif LEVELS.index(l)<=routes[k]:s='allowed'
  elif e and e[0]>=now:s='approved_exception'
  elif e:s='expired_exception'
  else:s='blocked'
  out.append(dict(id=i,destination=k[0],channel=k[1],classification=l,status=s,exception_through=e[0].isoformat() if e else None))
 order=('blocked','expired_exception','unknown_route','approved_exception','allowed');out.sort(key=lambda r:(order.index(r['status']),r['id']))
 return dict(as_of=asof,transfers=out,hold=sum(r['status'] in order[:3] for r in out))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Gate outbound metadata against declared data handling policy');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=assess(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not a.report_only and o['hold']>0)
if __name__=='__main__':raise SystemExit(main())
