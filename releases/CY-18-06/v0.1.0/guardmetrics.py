import argparse,json,math,re,statistics,sys
def score(x,n,confidence):
 if not n:return None
 z=statistics.NormalDist().inv_cdf((1+confidence)/2)
 sq=z*z;rate=x/n;term=1+sq/n
 center=(rate+sq/(2*n))/term
 spread=z*math.sqrt(rate*(1-rate)/n+sq/(4*n*n))/term
 return [rate,max(0,center-spread),min(1,center+spread)]
def evaluate(d):
 if not isinstance(d,dict) or set(d)!={'model_sha256','criteria','cohorts'} or not isinstance(d['model_sha256'],str) or not re.fullmatch('[a-f0-9]{64}',d['model_sha256']):raise ValueError('invalid evidence envelope')
 p=d['criteria'];co=d['cohorts']
 if not isinstance(p,dict) or set(p)!={'confidence_percent','minimum_n','minimum_flagged_positive_ppm','maximum_flagged_negative_ppm'} or any(type(i) is not int for i in p.values()) or not 50<=p['confidence_percent']<=99 or not 1<=p['minimum_n']<=1000000000 or any(not 0<=p[k]<=1000000 for k in ('minimum_flagged_positive_ppm','maximum_flagged_negative_ppm')) or not isinstance(co,list) or not 1<=len(co)<=5000:raise ValueError('invalid evidence criteria')
 conf=p['confidence_percent']/100;seen=set();result=[]
 for x in co:
  if not isinstance(x,dict) or set(x)!={'cohort','flagged_positive','total_positive','flagged_negative','total_negative'} or not isinstance(x['cohort'],str) or not re.fullmatch('[A-Za-z0-9._-]{1,80}',x['cohort']) or x['cohort'] in seen:raise ValueError('invalid or duplicate cohort')
  seen.add(x['cohort']);a,n,b,m=(x[k] for k in ('flagged_positive','total_positive','flagged_negative','total_negative'))
  if any(type(v) is not int or not 0<=v<=1000000000 for v in (a,n,b,m)) or a>n or b>m:raise ValueError('invalid cohort counts')
  reasons=[];pos=score(a,n,conf);neg=score(b,m,conf)
  if min(n,m)<p['minimum_n']:reasons.append('cohort_too_small')
  else:
   if pos[1]<p['minimum_flagged_positive_ppm']/1000000:reasons.append('positive_lower_bound_below_minimum')
   if neg[2]>p['maximum_flagged_negative_ppm']/1000000:reasons.append('negative_upper_bound_above_maximum')
  result.append({'cohort':x['cohort'],'positive_n':n,'negative_n':m,'positive_rate_interval':pos,'negative_rate_interval':neg,'status':'review' if reasons else 'meets_declared_bounds','issues':reasons})
 return {'model_sha256':d['model_sha256'],'confidence_percent':p['confidence_percent'],'results':sorted(result,key=lambda x:x['cohort']),'meets_all_declared_bounds':all(not x['issues'] for x in result)}
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError('duplicate JSON key')
  out[k]=v
 return out
def main():
 p=argparse.ArgumentParser(description='GuardMetrics | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('file');a=p.parse_args()
 try:
  with open(a.file,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  r=evaluate(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(r,indent=2))
  return 0 if r['meets_all_declared_bounds'] else 1
 except (OSError,ValueError,RecursionError) as e:print('GuardMetrics:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
