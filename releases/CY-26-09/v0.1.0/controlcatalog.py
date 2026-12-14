import argparse,csv,io,json,re,sys
from collections import Counter
CLASSES={'public','internal','restricted'}
def compile_matrix(d):
 if not isinstance(d,dict) or set(d)!={'design','controls','evidence'}:raise ValueError('invalid control bundle')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def arr(x,cap=50000):
  if not isinstance(x,list) or len(x)>cap:raise ValueError('invalid array')
  return x
 x=d['design'];lib={};ev={};flows={};seen=set()
 if not isinstance(x,dict) or set(x)!={'flows','counts'}:raise ValueError('expected BoundaryCanvas report')
 for f in arr(x['flows']):
  if not isinstance(f,dict) or set(f)!={'flow','source','target','crosses_boundary','class','review'} or any(not tok(f[k]) for k in ('flow','source','target')) or f['flow'] in flows or type(f['crosses_boundary']) is not bool or not isinstance(f['class'],str) or f['class'] not in CLASSES or any(not tok(a) for a in arr(f['review'],20)):raise ValueError('invalid design row')
  flows[f['flow']]=f
 if not isinstance(x['counts'],dict) or x['counts']!=dict(Counter(k for f in flows.values() for k in f['review'])):raise ValueError('design issue summary mismatch')
 for c in arr(d['controls'],1000):
  if not isinstance(c,dict) or set(c)!={'control','owner','classes','boundary_only'} or any(not tok(c[k]) for k in ('control','owner')) or c['control'] in lib or type(c['boundary_only']) is not bool:raise ValueError('invalid control library')
  a=arr(c['classes'],3)
  if not a or any(not isinstance(j,str) or j not in CLASSES for j in a) or len(set(a))!=len(a):raise ValueError('invalid classes')
  lib[c['control']]=c
 lookup={(scope,edge):[c for c,x in sorted(lib.items()) if scope in x['classes'] and (edge or not x['boundary_only'])] for scope in CLASSES for edge in (False,True)}
 cells=sum(len(lookup[f['class'],f['crosses_boundary']]) for f in flows.values())
 if cells>100000:raise ValueError('mapping exceeds 100000 cells')
 for a in arr(d['evidence']):
  if not isinstance(a,dict) or set(a)!={'flow','control','status','receipt'} or any(not tok(a[k]) for k in ('flow','control','receipt')) or a['status'] not in ('pass','fail','not_tested') or a['flow'] not in flows or a['control'] not in lib or a['receipt'] in seen:raise ValueError('invalid evidence record')
  id=a['flow'],a['control'];f=flows[id[0]]
  if id in ev or id[1] not in lookup[f['class'],f['crosses_boundary']]:raise ValueError('duplicate or out-of-scope evidence')
  ev[id]=a;seen.add(a['receipt'])
 out=[];unmapped=[]
 for k,f in sorted(flows.items()):
  controls=lookup[f['class'],f['crosses_boundary']]
  if not controls:unmapped.append(k)
  for c in controls:
   r=ev.get((k,c));out.append({'flow':k,'control':c,'owner':lib[c]['owner'],'status':r['status'] if r else 'no_receipt','receipt':r['receipt'] if r else None})
 return {'matrix':out,'counts':dict(sorted(Counter(r['status'] for r in out).items())),'flows_without_controls':unmapped,'flows_with_design_review':sorted(k for k,f in flows.items() if f['review'])}
def as_csv(result):
 out=io.StringIO(newline='')
 writer=csv.DictWriter(out,fieldnames=['flow','control','owner','status','receipt'],lineterminator='\r\n')
 writer.writeheader()
 for row in result['matrix']:
  clean={k:("'" + v if isinstance(v,str) and v.startswith(('-','+','=','@','\t','\r')) else v) for k,v in row.items()}
  writer.writerow(clean)
 return out.getvalue().encode('utf-8')
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='ControlCatalog | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');p.add_argument('--format',choices=['json','csv'],default='json');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  r=compile_matrix(json.loads(b.decode(),object_pairs_hook=unique))
  if a.format=='csv':sys.stdout.buffer.write(as_csv(r))
  else:print(json.dumps(r,indent=2))
  return 0
 except (ValueError,OSError,RecursionError) as e:print('ControlCatalog:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
