import argparse,json,re,sys,hashlib
from datetime import date
from collections import Counter
def assess(d):
 if not isinstance(d,dict) or set(d)!={'as_of','sample','owners','reviews'}:raise ValueError('invalid evidence export')
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected YYYY-MM-DD')
  return date.fromisoformat(s)
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def sha(s):return isinstance(s,str) and bool(re.fullmatch('[a-f0-9]{64}',s))
 now=day(d['as_of']);s=d['sample'];owners=d['owners'];reviews=d['reviews'];checks={}
 if not isinstance(s,dict) or set(s)!={'scheme','seed','frame_sha256','strata'} or s['scheme']!='FramePick-v1' or not tok(s['seed']) or not sha(s['frame_sha256']) or not isinstance(s['strata'],dict) or len(s['strata'])>1000:raise ValueError('invalid FramePick report')
 if not isinstance(owners,dict) or any(k not in s['strata'] or not tok(v) for k,v in owners.items()) or not isinstance(reviews,list) or len(reviews)>50000:raise ValueError('invalid owners or reviews')
 table=s['strata'];keys=set()
 for k,v in table.items():
  if not tok(k) or not isinstance(v,dict) or set(v)!={'population','requested','shortfall','selected'} or any(type(v[x]) is not int or not 0<=v[x]<=50000 for x in ('population','requested','shortfall')) or not isinstance(v['selected'],list) or any(not tok(a) for a in v['selected']) or len(set(v['selected']))!=len(v['selected']) or len(v['selected'])!=min(v['population'],v['requested']) or v['shortfall']!=max(v['requested']-v['population'],0):raise ValueError('invalid sample selection')
  keys.update((k,a) for a in v['selected'])
  if len(keys)>50000:raise ValueError('too many selected items')
 identity=hashlib.sha256(json.dumps(s,separators=(',',':'),sort_keys=True).encode()).hexdigest()
 for r in reviews:
  if not isinstance(r,dict) or set(r)!={'stratum','id','reviewer','reviewed','sample_sha256','evidence_sha256','decision'} or any(not tok(r[k]) for k in ('stratum','id','reviewer')) or not sha(r['sample_sha256']) or not sha(r['evidence_sha256']) or r['decision'] not in ('pass','finding','unable'):raise ValueError('invalid review')
  k=(r['stratum'],r['id'])
  if k in checks or k not in keys or day(r['reviewed'])>now:raise ValueError('duplicate, unselected or future review')
  checks[k]=r
 out={}
 for k,v in sorted(table.items()):
  items=[]
  for a in v['selected']:
   r=checks.get((k,a))
   if r is None:state='missing_review'
   elif r['sample_sha256']!=identity:state='sample_mismatch'
   elif k not in owners:state='missing_owner'
   elif r['reviewer']==owners[k]:state='owner_not_independent'
   else:state=r['decision']
   items.append({'id':a,'state':state,'evidence_sha256':r['evidence_sha256'] if r and state in ('pass','finding','unable') else None})
  tally=Counter(a['state'] for a in items)
  status='no_sample_requested' if not v['requested'] else ('ready' if not v['shortfall'] and tally['pass']==v['requested'] else 'follow_up')
  out[k]={'status':status,'shortfall':v['shortfall'],'counts':dict(sorted(tally.items())),'items':items}
 return {'sample_sha256':identity,'strata':out}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='SampleVerdict | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(assess(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('SampleVerdict:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
