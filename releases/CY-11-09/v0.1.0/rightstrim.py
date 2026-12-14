import argparse,json,re,sys
from datetime import date
from collections import Counter
RIGHTS={'view','download','edit','reshare'}
def shrink(d):
 if not isinstance(d,dict) or set(d)!={'as_of','allowed','sharing'}:raise ValueError('expected as_of, allowed and sharing')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',x))
 def day(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected ISO date')
  return date.fromisoformat(x)
 def rights(x):
  if not isinstance(x,list) or not x or any(not isinstance(k,str) or k not in RIGHTS for k in x) or len(set(x))!=len(x):raise ValueError('invalid or duplicate right')
  return set(x)
 def base(r):
  if any(not tok(r[k]) for k in ('file','principal')):raise ValueError('invalid file or principal')
  return r['file'],r['principal']
 now=day(d['as_of']);allow={};out=[];seen=set()
 if any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('allowed','sharing')):raise ValueError('invalid export arrays')
 for a in d['allowed']:
  if not isinstance(a,dict) or set(a)!={'file','principal','rights','expires'}:raise ValueError('invalid policy row')
  k=base(a)
  if k in allow:raise ValueError('duplicate approval')
  allow[k]=(rights(a['rights']),day(a['expires']))
 for x in d['sharing']:
  if not isinstance(x,dict) or set(x)!={'file','principal','rights','expires','record','source','inherits_from'} or not tok(x['record']) or x['record'] in seen or x['source'] not in ('direct','inherited') or (x['source']=='direct' and x['inherits_from'] is not None) or (x['source']=='inherited' and not tok(x['inherits_from'])):raise ValueError('invalid or duplicate share record')
  k=base(x);seen.add(x['record']);active=rights(x['rights']);expires=day(x['expires']) if x['expires'] is not None else None
  bound=allow.get(k);why=[];end=expires;kept=active
  if expires is not None and expires<now:
   action='already_expired';kept=set()
  else:
   if bound is None or bound[1]<now:
    why.append('no_current_approval');kept=set();end=None
   else:
    kept=active&bound[0]
    if active-kept:why.append('excess_rights')
    if expires is None or expires>bound[1]:why.append('expiry_exceeds_approval');end=bound[1]
   action=('review_inheritance' if x['source']=='inherited' else ('remove_direct' if not kept else 'narrow_direct')) if why else 'no_change'
  out.append({'record':x['record'],'file':k[0],'principal':k[1],'proposal':action,'reason':why,'candidate_rights':sorted(kept) if action=='narrow_direct' else None,'candidate_expiry':end.isoformat() if action=='narrow_direct' and end else None,'inherits_from':x['inherits_from'] if action=='review_inheritance' else None})
 return {'shares':sorted(out,key=lambda r:(r['file'],r['principal'],r['record'])),'counts':dict(sorted(Counter(x['proposal'] for x in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='RightsTrim | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(shrink(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('RightsTrim:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
