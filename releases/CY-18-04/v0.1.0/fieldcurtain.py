import argparse,json,sys,re
def scrub(d):
 if not isinstance(d,dict) or set(d)!={'record','rules'} or not isinstance(d['record'],dict) or not isinstance(d['rules'],list) or len(d['rules'])>200:raise ValueError('invalid record and rules')
 root=json.loads(json.dumps(d['record'],allow_nan=False))
 rules=[]; counts={}
 for r in d['rules']:
  if not isinstance(r,str) or len(r)>256 or not re.fullmatch(r'(?:[\w-]+\.|\*\.)*[\w-]+',r,re.ASCII) or r in counts:raise ValueError('invalid or duplicate rule')
  rules.append(r.split('.'));counts[r]=0
 for p in sorted(rules,key=lambda x:(-len(x),x)):
  nodes=[root]
  for k in p[:-1]:
   nodes=[value for n in nodes for value in (n if k=='*' and isinstance(n,list) else ([n[k]] if k!='*' and isinstance(n,dict) and k in n else []))]
   if len(nodes)>100000:raise ValueError('too many containers')
  for n in nodes:
   if isinstance(n,dict) and p[-1] in n:
    del n[p[-1]];counts['.'.join(p)]+=1
 return {'record':root,'removals':dict(sorted(counts.items())),'unmatched_rules':sorted(k for k,v in counts.items() if not v)}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='FieldCurtain | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
 p.add_argument('input');p.add_argument('--require-match',action='store_true');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('input exceeds 8 MiB')
  o=scrub(json.loads(b.decode(),object_pairs_hook=unique))
  if a.require_match and o['unmatched_rules']:raise ValueError('at least one rule matched no field')
  print(json.dumps(o,indent=2,allow_nan=False));return 0
 except (OSError,ValueError,RecursionError) as e:print('FieldCurtain:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
