# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
SPLITS=('train','validation','test')
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',x):raise ValueError('invalid identifier')
 return x
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def examine(stream,allowed):
 ok=set(map(label,allowed));counts=collections.Counter();by_split=collections.Counter();hash_splits={};group_splits={};seen=set();duplicates=0
 if not ok or len(ok)!=len(allowed) or len(ok)>100:raise ValueError('supply 1–100 distinct approved sources')
 size=0
 for i in range(300001):
  raw=stream.readline(8193)
  if not raw:break
  size+=len(raw)
  if i>=300000 or len(raw)>8192 or size>48*1024**2:raise ValueError('input limit exceeded')
  if not raw.strip():continue
  try:
   x=parse(raw)
   if not isinstance(x,dict) or set(x)!={'id','source','split','group','content_sha256','approved'}:raise ValueError('unexpected row fields')
   k=label(x['id']);s=label(x['source']);g=label(x['group']) if x['group'] is not None else None;sp=x['split'];h=x['content_sha256']
   if sp not in SPLITS or not isinstance(h,str) or not re.fullmatch(r'[a-fA-F0-9]{64}',h) or type(x['approved']) is not bool:raise ValueError('invalid split, digest or decision')
   h=h.lower()
   if k in seen:duplicates+=1
   else:seen.add(k)
   if not x['approved']:counts['unapproved_rows']+=1
   if s not in ok:counts['outside_source_scope']+=1
   hash_splits.setdefault(h,set()).add(sp)
   if g is not None:group_splits.setdefault(g,set()).add(sp)
   by_split[sp]+=1
  except ValueError as e:raise ValueError('line '+str(i+1)+': '+str(e)) from None
 counts['duplicate_ids']=duplicates
 counts['cross_split_contents']=sum(len(s)>1 for s in hash_splits.values())
 counts['cross_split_groups']=sum(len(s)>1 for s in group_splits.values())
 counts['empty_input']=int(not seen)
 return dict(split_counts={s:by_split[s] for s in SPLITS},issue_counts=dict(counts),ready=not any(counts.values()))
def main():
 p=argparse.ArgumentParser(description='Check local training dataset evidence without exporting rows')
 p.add_argument('source');p.add_argument('--allow-source',required=True,action='append');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':o=examine(sys.stdin.buffer,a.allow_source)
  else:
   with open(a.source,'rb') as f:o=examine(f,a.allow_source)
 except (ValueError,RecursionError,OSError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not a.report_only and not o['ready'])
if __name__=='__main__':raise SystemExit(main())
