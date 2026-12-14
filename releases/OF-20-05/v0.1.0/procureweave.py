import argparse,json,re,sys
from fractions import Fraction
def rank(d):
 if not isinstance(d,dict) or set(d)!={'criteria','offers'}:raise ValueError('expected criteria and offers arrays')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 if not isinstance(d['criteria'],list) or not 1<=len(d['criteria'])<=100 or not isinstance(d['offers'],list) or len(d['offers'])>5000:raise ValueError('invalid array lengths')
 crit={};offers={};weight=0
 for x in d['criteria']:
  if not isinstance(x,dict) or set(x)!={'id','weight','minimum','required'} or not tok(x['id']) or x['id'] in crit or type(x['weight']) is not int or not 1<=x['weight']<=10000 or type(x['minimum']) is not int or not 0<=x['minimum']<=100 or type(x['required']) is not bool:raise ValueError('invalid criterion')
  crit[x['id']]=x;weight+=x['weight']
 for a in d['offers']:
  if not isinstance(a,dict) or set(a)!={'id','evidence'} or not tok(a['id']) or a['id'] in offers or not isinstance(a['evidence'],list) or len(a['evidence'])>len(crit):raise ValueError('invalid offer')
  ev={}
  for x in a['evidence']:
   if not isinstance(x,dict) or set(x)!={'criterion','score','receipt'} or not tok(x['criterion']) or x['criterion'] not in crit or x['criterion'] in ev or type(x['score']) is not int or not 0<=x['score']<=100 or not tok(x['receipt']):raise ValueError('invalid criterion evidence')
   ev[x['criterion']]=x
  offers[a['id']]=ev
 out=[]
 for a,ev in offers.items():
  reasons=[];low=0;unresolved=0;detail=[]
  for k,c in sorted(crit.items()):
   r=ev.get(k)
   if r is None:
    unresolved+=c['weight']*100
    if c['required']:reasons.append({'criterion':k,'reason':'required_evidence_missing'})
    detail.append({'criterion':k,'observed':False,'receipt':None})
   else:
    low+=r['score']*c['weight']
    if c['required'] and r['score']<c['minimum']:reasons.append({'criterion':k,'reason':'required_minimum_not_met'})
    detail.append({'criterion':k,'observed':True,'receipt':r['receipt']})
  hi=low+unresolved
  out.append((a,low,hi,reasons,detail))
 # Exclude mandatory failures from comparative recommendations. Rank guarantees by complete bounds, never reweight missing evidence.
 eligible=[r for r in out if not r[3]];ranked=[];intervals=sorted((r[2],r[0]) for r in eligible)
 for a,low,hi,reasons,detail in sorted(out,key=lambda x:(bool(x[3]),-x[1],x[0])):
  guaranteed_above=0
  if not reasons:
   from bisect import bisect_left
   guaranteed_above=bisect_left(intervals,(low,''))
  ranked.append({'offer':a,'state':'blocked' if reasons else 'eligible','weighted_score_min':str(Fraction(low,weight)),'weighted_score_max':str(Fraction(hi,weight)),'strictly_above_eligible_count':guaranteed_above,'blocked_by':reasons,'criteria':detail})
 return {'offers':ranked,'eligible_count':len(eligible)}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='ProcureWeave | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(rank(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('ProcureWeave:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
