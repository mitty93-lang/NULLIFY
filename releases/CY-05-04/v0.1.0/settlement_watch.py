# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
OPS=('authorize','capture','refund')
def tag(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',x):raise ValueError('invalid opaque identifier')
 return x
def fields(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected '+f)
def reconcile(d):
 fields(d,'events')
 if not isinstance(d['events'],list) or len(d['events'])>200000:raise ValueError('invalid collection size')
 seen={};rows=collections.defaultdict(list);duplicates=0
 for x in d['events']:
  fields(x,'event payment reference operation currency minor')
  i,p,r=map(tag,(x['event'],x['payment'],x['reference']))
  op=x['operation'];c=x['currency'];n=x['minor']
  if op not in OPS or not isinstance(c,str) or not re.fullmatch('[A-Z]{3}',c) or type(n) is not int or not 1<=n<=10**12:raise ValueError('invalid event operation, currency or amount')
  val=(p,r,op,c,n)
  if i in seen:
   if seen[i]!=val:raise ValueError('conflicting repeated event ID')
   duplicates+=1;continue
  seen[i]=val;rows[p].append((r,op,c,n))
 out=[];counts=collections.Counter()
 for p,v in sorted(rows.items()):
  data={};clashes=set();cc=set();issues=[]
  for ref,op,c,n in v:
   cc.add(c);key=(op,ref)
   if key in data:
    if (c,n)!=data[key]:clashes.add(op+':'+ref)
   else:data[key]=(c,n)
  if len(cc)!=1:issues.append('mixed_currency')
  if clashes:issues.append('conflicting_operation_reference')
  amounts=None
  if len(cc)==1 and not clashes:
   amounts=dict.fromkeys(OPS,0)
   for (op,_),(_,n) in data.items():amounts[op]+=n
   if amounts['capture']>amounts['authorize']:issues.append('capture_over_authorization')
   if amounts['refund']>amounts['capture']:issues.append('refund_over_capture')
  if len(data)<len(v):issues.append('repeated_operation_reference')
  counts.update(issues)
  out.append(dict(payment=p,currency=next(iter(cc)) if len(cc)==1 else None,minor_totals=amounts,duplicate_operation_rows=len(v)-len(data),issues=issues))
 out.sort(key=lambda x:(not x['issues'],x['payment']))
 return dict(payments=out,issue_counts=dict(counts),identical_event_replays=duplicates)
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Reconcile redacted payment event exports offline')
 p.add_argument('source');p.add_argument('--fail-on-review',action='store_true');a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=reconcile(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_review and bool(out['issue_counts']))
if __name__=='__main__':raise SystemExit(main())
