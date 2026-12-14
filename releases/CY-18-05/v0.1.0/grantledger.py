import argparse,json,re,sys
from datetime import date
from collections import Counter
def audit(d):
 if not isinstance(d,dict) or set(d)!={'as_of','register','assignments'}:raise ValueError('invalid document')
 def token(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 now=day(d['as_of']);reg={};seen=set();out=[]
 if any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('register','assignments')):raise ValueError('invalid record arrays')
 for r in d['register']:
  if not isinstance(r,dict) or set(r)!={'agent','tool','operation','effect','owner','approval','expires','min_reviewers'} or any(not token(r[k]) for k in ('agent','tool','operation','owner','approval')) or r['effect'] not in ('read','write') or type(r['min_reviewers']) is not int or not 0<=r['min_reviewers']<=10 or (r['effect']=='write' and r['min_reviewers']==0):raise ValueError('invalid authorization rule')
  key=r['agent'],r['tool'],r['operation']
  if key in reg:raise ValueError('duplicate authorization rule')
  reg[key]=(r,day(r['expires']))
 for r in d['assignments']:
  if not isinstance(r,dict) or set(r)!={'id','agent','tool','operation','effect','owner','approval','reviewers','effective_until'} or any(not token(r[k]) for k in ('id','agent','tool','operation','owner','approval')) or r['id'] in seen or r['effect'] not in ('read','write') or not isinstance(r['reviewers'],list) or len(r['reviewers'])>10 or any(not token(x) for x in r['reviewers']) or len(set(r['reviewers']))!=len(r['reviewers']):raise ValueError('invalid assignment')
  seen.add(r['id']);end=day(r['effective_until']);entry=reg.get((r['agent'],r['tool'],r['operation']));notes=[]
  if end<now:notes.append('assignment_expired')
  if entry is None:notes.append('no_registered_permission')
  else:
   p,expires=entry
   if expires<now:notes.append('approval_expired')
   if end>expires:notes.append('assignment_outlives_approval')
   if r['approval']!=p['approval']:notes.append('approval_reference_differs')
   if r['owner']!=p['owner']:notes.append('owner_differs')
   if r['effect']!=p['effect']:notes.append('effect_differs')
   if len(set(r['reviewers'])-{r['owner'],p['owner'],r['agent']})<p['min_reviewers']:notes.append('insufficient_independent_reviewers')
  out.append({'assignment':r['id'],'agent':r['agent'],'tool':r['tool'],'operation':r['operation'],'decision':'review' if notes else 'matches_register','issues':notes})
 return {'assignments':sorted(out,key=lambda a:(a['decision']!='review',a['assignment'])),'issue_counts':dict(sorted(Counter(k for a in out for k in a['issues']).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='GrantLedger | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(audit(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('GrantLedger:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
