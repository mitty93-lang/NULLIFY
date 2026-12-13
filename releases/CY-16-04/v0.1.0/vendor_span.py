# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,160}',s):raise ValueError('invalid identifier')
 return s
def exact(obj,f):
 if not isinstance(obj,dict) or set(obj)!=set(f.split()):raise ValueError('expected fields '+f)
def classify(data):
 exact(data,'services suppliers links threshold')
 n=data['threshold']
 if type(n) is not int or not 1<=n<=20000:raise ValueError('threshold must be integer 1–20000')
 for k,maxval in [('services',20000),('suppliers',10000),('links',100000)]:
  if not isinstance(data[k],list) or len(data[k])>maxval:raise ValueError('invalid '+k+' list')
 vendors=set(map(token,data['suppliers']))
 if len(vendors)!=len(data['suppliers']):raise ValueError('duplicate supplier')
 svc={}
 for x in data['services']:
  exact(x,'id owner critical')
  k=token(x['id']);token(x['owner'])
  if k in vendors or k in svc or type(x['critical']) is not bool:raise ValueError('duplicate ID or invalid critical flag')
  svc[k]=x
 downstream=collections.defaultdict(set); out={v:[] for v in vendors};degree={v:0 for v in vendors}
 for x in data['links']:
  exact(x,'consumer supplier')
  k=token(x['consumer']);v=token(x['supplier'])
  if (k not in svc and k not in vendors) or v not in vendors or v in downstream[k]:raise ValueError('unknown endpoint or duplicate link')
  downstream[k].add(v)
  if k in vendors:degree[v]+=1;out[k].append(v)
 q=collections.deque(sorted(k for k in vendors if not degree[k]));nseen=0; order=[]
 while q:
  k=q.popleft();nseen+=1;order.append(k)
  for v in sorted(out[k]):
   degree[v]-=1
   if not degree[v]:q.append(v)
 if nseen!=len(vendors):raise ValueError('supplier dependency cycle')
 indexes=sorted(svc); masks={v:0 for v in vendors}; direct={v:0 for v in vendors};critical=0
 for bit,k in enumerate(indexes):
  z=1<<bit
  if svc[k]['critical']:critical|=z
  for v in downstream[k]:masks[v]|=z;direct[v]|=z
 for k in order:
  for v in out[k]:masks[v]|=masks[k]
 rows=[]
 for k in vendors:
  mask=masks[k]; alln=mask.bit_count(); cn=(mask&critical).bit_count()
  rows.append(dict(supplier=k,direct_services=direct[k].bit_count(),affected_services=alln,critical_services=cn,concentration=cn>=n))
 rows.sort(key=lambda x:(-x['critical_services'],-x['affected_services'],x['supplier']))
 single=[dict(id=k,owner=svc[k]['owner'],supplier=next(iter(downstream[k]))) for k in indexes if svc[k]['critical'] and len(downstream[k])==1]
 unknown=[dict(id=k,owner=svc[k]['owner']) for k in indexes if not downstream[k]]
 return dict(suppliers=rows,critical_with_one_direct_supplier=single,services_without_supplier_records=unknown)
def parse(raw):
 def pairs(rows):
  out={}
  for k,v in rows:
   if k in out:raise ValueError('duplicate JSON key')
   out[k]=v
  return out
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Measure vendor concentration from offline dependency exports');p.add_argument('source');p.add_argument('--fail-concentration',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=classify(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_concentration and any(x['concentration'] for x in out['suppliers']))
if __name__=='__main__':raise SystemExit(main())
