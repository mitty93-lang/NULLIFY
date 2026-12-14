import argparse,json,re,sys
from collections import Counter
CLASSES={'public','internal','restricted'}
def design(d):
 if not isinstance(d,dict) or set(d)!={'zones','services','flows'}:raise ValueError('expected zones, services and flows')
 def atom(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,64}',x))
 def rows(k,n):
  x=d[k]
  if not isinstance(x,list) or len(x)>n:raise ValueError('record limit exceeded')
  return x
 def keyed(records,fields,k):
  out={}
  for r in records:
   if not isinstance(r,dict) or set(r)!=fields or not atom(r[k]) or r[k] in out:raise ValueError('invalid or duplicate design ID')
   out[r[k]]=r
  return out
 z=keyed(rows('zones',1000),{'id','kind'},'id');s=keyed(rows('services',5000),{'id','zone','owner'},'id')
 if any(r['kind'] not in ('external','shared','restricted') for r in z.values()):raise ValueError('invalid zone kind')
 for x in s.values():
  if not atom(x['zone']) or x['zone'] not in z or (x['owner'] is not None and not atom(x['owner'])):raise ValueError('invalid service boundary or owner')
 f=keyed(rows('flows',20000),{'id','source','target','data_class','purpose','approval'},'id');seen=set();checks=[]
 for k,x in sorted(f.items()):
  a,b=x['source'],x['target']
  if not atom(a) or not atom(b) or a not in s or b not in s or a==b or not isinstance(x['data_class'],str) or x['data_class'] not in CLASSES or not atom(x['purpose']) or (x['approval'] is not None and not atom(x['approval'])):raise ValueError('invalid data flow')
  sig=(a,b,x['data_class'],x['purpose'])
  if sig in seen:raise ValueError('duplicate directed data flow')
  seen.add(sig);cross=s[a]['zone']!=s[b]['zone'];m=[]
  if cross and x['approval'] is None:m.append('boundary_approval_missing')
  if z[s[b]['zone']]['kind']=='external' and x['data_class']=='restricted':m.append('restricted_transfer_to_external')
  if s[a]['owner'] is None or s[b]['owner'] is None:m.append('service_owner_missing')
  checks.append({'flow':k,'source':a,'target':b,'crosses_boundary':cross,'class':x['data_class'],'review':m})
 return z,s,checks
def dot(z,s,flows):
 lines=['digraph boundaries {','  graph [rankdir=LR];','  node [shape=box];']
 nid={k:'n'+str(i) for i,k in enumerate(sorted(s))}
 clusters={k:[] for k in z}
 for k,r in sorted(s.items()):clusters[r['zone']].append(k)
 for i,(k,row) in enumerate(sorted(z.items())):
  lines+=['  subgraph cluster_'+str(i)+' {','    label="'+k+' ('+row['kind']+')";']
  lines+=['    '+nid[n]+' [label="'+n+'"];' for n in clusters[k]]
  lines+=['  }']
 for f in flows:
  style=' [color=red, style=dashed, label="' if f['review'] else ' [color=black, label="'
  lines+=['  '+nid[f['source']]+' -> '+nid[f['target']]+style+f['class']+'"];']
 lines+=['}'];return '\n'.join(lines)+'\n'
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='BoundaryCanvas | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');p.add_argument('--format',choices=['json','dot'],default='json');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  z,s,c=design(json.loads(b.decode(),object_pairs_hook=unique))
  if a.format=='dot':print(dot(z,s,c),end='')
  else: print(json.dumps({'flows':c,'counts':dict(sorted(Counter(i for row in c for i in row['review']).items()))},indent=2))
  return 0
 except (OSError,ValueError,RecursionError) as e:print('BoundaryCanvas:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
