# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,math,random,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def bounds(x,limit):
 if not isinstance(x,list) or len(x)!=3 or any(type(v) not in (int,float) or not 0<=v<=limit for v in x) or not x[0]<=x[1]<=x[2]:raise ValueError('expected ordered [low, mode, high] within bounds')
 return x
def sample(a,r):
 lo,mode,hi=a
 if lo==hi:return lo
 return r.triangular(lo,hi,mode)
def poisson(rate,r):
 # Split larger rates to keep each inversion numerically stable.
 n=0
 while rate>0:
  cx=min(rate,20);rate-=cx;cut=math.exp(-cx);p=r.random()
  while p>cut:
   n+=1;p*=r.random()
 return n
def quant(seq,p):
 x=p*(len(seq)-1);i=int(x)
 return seq[i]+(seq[min(i+1,len(seq)-1)]-seq[i])*(x-i)
def summarize(vals,threshold):
 vals=sorted(vals);n=len(vals)
 return dict(mean=round(math.fsum(vals)/n,2),p50=round(quant(vals,.5),2),p90=round(quant(vals,.9),2),p95=round(quant(vals,.95),2),share_over_threshold=round(sum(v>threshold for v in vals)/n,6))
def model(d,n,seed):
 if type(n) is not int or not 100<=n<=50000:raise ValueError('trials must be 100–50000')
 if type(seed) is not int or not 0<=seed<2**32:raise ValueError('seed must be a 32-bit unsigned integer')
 fields={'title','frequency','impact','control_frequency','control_impact','threshold','currency'}
 if not isinstance(d,dict) or set(d)!=fields:raise ValueError('invalid input fields')
 if not isinstance(d['title'],str) or not 1<=len(d['title'])<=200:raise ValueError('invalid title')
 if not isinstance(d['currency'],str) or not re.fullmatch('[A-Z]{3}',d['currency']):raise ValueError('expected 3-letter currency')
 freq=bounds(d['frequency'],40);impact=bounds(d['impact'],1e12)
 cf=bounds(d['control_frequency'],1);ci=bounds(d['control_impact'],1)
 th=d['threshold']
 if type(th) not in (int,float) or not 0<=th<=1e14:raise ValueError('invalid threshold')
 base=[];control=[];saving=[];r=random.Random(seed)
 for i in range(n):
  total=res=0.0;events=poisson(sample(freq,r),r);remainf=sample(cf,r);remaini=sample(ci,r)
  for j in range(events):
   loss=sample(impact,r);keep=r.random()<remainf
   total+=loss
   if keep:res+=loss*remaini
  base.append(total);control.append(res);saving.append(max(0,total-res))
 return dict(title=d['title'],currency=d['currency'],trials=n,seed=seed,threshold=th,baseline=summarize(base,th),controlled=summarize(control,th),avoided=summarize(saving,th))
def parse(raw):
 def pairs(items):
  o={}
  for k,v in items:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Estimate annual cyber loss from explicit scenario assumptions')
 p.add_argument('source');p.add_argument('--trials',type=int,default=10000);p.add_argument('--seed',type=int,default=42)
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(1048577)
  else:
   with open(a.source,'rb') as f:raw=f.read(1048577)
  if len(raw)>1048576:raise ValueError('input exceeds 1 MB')
  data=model(parse(raw),a.trials,a.seed)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(data,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
