import argparse,json,sys,re,statistics
from datetime import date
from fractions import Fraction
def score(d):
 if not isinstance(d,dict) or set(d)!={'as_of','policy','history','today'}:raise ValueError('invalid export')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 today=day(d['as_of']);p=d['policy']
 if not isinstance(p,dict) or set(p)!={'min_days','max_age_days','minimum_delta','deviation_factor'}:raise ValueError('invalid policy')
 md,ma,gap,k=(p[x] for x in ('min_days','max_age_days','minimum_delta','deviation_factor'))
 if any(type(x) is not int for x in (md,ma,gap,k)) or not 5<=md<=ma<=365 or not 1<=gap<=1000000000 or not 1<=k<=20:raise ValueError('invalid baseline bounds')
 if any(not isinstance(d[x],list) or len(d[x])>100000 for x in ('history','today')):raise ValueError('invalid array')
 base={};seen=set()
 def values(x,fields):
  if not isinstance(x,dict) or set(x)!=fields or any(not tok(x[w]) for w in ('principal','metric')) or type(x['count']) is not int or not 0<=x['count']<=1000000000 or type(x['complete']) is not bool:raise ValueError('invalid observation')
  return x['principal'],x['metric']
 for x in d['history']:
  k0=values(x,{'principal','metric','count','complete','date'});when=day(x['date']);tag=(*k0,when)
  if when>=today or tag in seen:raise ValueError('overlapping or duplicate historical date')
  seen.add(tag)
  if x['complete'] and (today-when).days<=ma:base.setdefault(k0,[]).append(x['count'])
 now={}
 for x in d['today']:
  k0=values(x,{'principal','metric','count','complete'})
  if k0 in now:raise ValueError('duplicate current observation')
  now[k0]=x
 out=[]
 def measured(a):return int(a) if a.denominator==1 else str(a)
 for key in sorted(base.keys()|now.keys()):
  v=base.get(key,[]);x=now.get(key);center=None;band=None
  if x is None or not x['complete']:state='incomplete_observation'
  elif len(v)<md:state='insufficient_history'
  else:
   center=statistics.median([Fraction(z) for z in v]);mad=statistics.median([abs(Fraction(z)-center) for z in v]);band=max(Fraction(gap),k*mad)
   state='above_band' if x['count']-center>band else ('below_band' if center-x['count']>band else 'inside_band')
  out.append({'principal':key[0],'metric':key[1],'state':state,'complete_history_days':len(v),'median':measured(center) if center is not None else None,'band_half_width':measured(band) if band is not None else None})
 return {'as_of':d['as_of'],'series':out}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='ServicePulse | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(score(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('ServicePulse:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
