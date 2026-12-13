# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,100}',x):raise ValueError('invalid categorical label or subject ID')
 return x
def aggregate(d):
 if not isinstance(d,dict) or set(d)!={'k','records'}:raise ValueError('expected k and records')
 k=d['k']
 if type(k) is not int or not 2<=k<=1000:raise ValueError('k must be integer 2–1000')
 records=d['records']
 if not isinstance(records,list) or len(records)>200000:raise ValueError('records exceeds limit or is not an array')
 seen={};allcounts=collections.defaultdict(collections.Counter)
 for r in records:
  if not isinstance(r,dict) or set(r)!={'subject','cohort','category'}:raise ValueError('invalid record fields')
  s,g,c=(label(r[f]) for f in ('subject','cohort','category'))
  ref=(g,s)
  if ref in seen:
   if seen[ref]!=c:raise ValueError('subject must have one category within each cohort')
   continue
  seen[ref]=c;allcounts[g][c]+=1
 res={}
 for g,h in sorted(allcounts.items()):
  if sum(h.values())<k:continue
  hidden={c for c,v in h.items() if v<k}
  if len(hidden)==1 and len(h)>1:
   hidden.add(min((c for c in h if c not in hidden),key=lambda c:(h[c],c)))
  visible={c:h[c] for c in sorted(h) if c not in hidden}
  if not visible:continue
  res[g]=dict(cells=visible,suppression_applied=bool(hidden))
 return dict(k=k,cohorts=res)
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Publish thresholded categorical cohort counts');p.add_argument('source')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:b=f.read(16000001)
  if len(b)>16000000:raise ValueError('input exceeds 16 MB')
  out=aggregate(parse(b))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
