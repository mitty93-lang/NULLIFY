import argparse,json,re,sys
from datetime import date,timedelta
from collections import Counter
def review(d):
 if not isinstance(d,dict) or set(d)!={'as_of','days','cloud','windows','grants'}:raise ValueError('invalid evidence export')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',x))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 def arr(x):
  if not isinstance(x,list) or len(x)>50000:raise ValueError('invalid record array')
  return x
 now=day(d['as_of']);n=d['days'];c=d['cloud'];t={};windows={};seen=set();out=[]
 if type(n) is not int or not 1<=n<=366 or not isinstance(c,dict):raise ValueError('invalid requested window')
 cut=now-timedelta(days=n-1)
 for x in arr(c.get('accounts')):
  if not isinstance(x,dict) or not tok(x.get('provider')) or not tok(x.get('account')) or not isinstance(x.get('issues'),list) or any(not tok(z) for z in x['issues']):raise ValueError('invalid CloudRoster row')
  k=x['provider'],x['account']
  if k in t:raise ValueError('duplicate account evidence')
  t[k]=sorted(set(x['issues']))
 for x in arr(d['windows']):
  if not isinstance(x,dict) or set(x)!={'provider','account','start','end','complete'} or any(not tok(x[k]) for k in ('provider','account')) or type(x['complete']) is not bool:raise ValueError('invalid audit window')
  k=x['provider'],x['account'];a,b=day(x['start']),day(x['end'])
  if k in windows or a>b or b>now:raise ValueError('duplicate or inconsistent audit window')
  windows[k]=(a,b,x['complete'])
 for x in arr(d['grants']):
  if not isinstance(x,dict) or set(x)!={'provider','account','grant','principal','role','assigned','last_used','protected'} or any(not tok(x[k]) for k in ('provider','account','grant','principal','role')) or type(x['protected']) is not bool:raise ValueError('invalid grant record')
  k=x['provider'],x['account'];g=(*k,x['grant'])
  if g in seen:raise ValueError('duplicate grant ID in provider-account')
  seen.add(g);a=day(x['assigned']);u=day(x['last_used']) if x['last_used'] is not None else None
  if a>now or (u is not None and not a<=u<=now):raise ValueError('inconsistent assignment/usage chronology')
  account=t.get(k);w=windows.get(k)
  if x['protected']:state='protected_manual_review'
  elif u is not None and u>=cut:state='activity_observed'
  elif a>cut:state='recent_assignment'
  elif account is None or any(z in account for z in ('unregistered','account_not_observed','provider_snapshot_missing','not_evaluable_partial_snapshot')):state='account_evidence_incomplete'
  elif w is None or not w[2] or w[0]>cut or w[1]<now:state='usage_evidence_incomplete'
  else:state='candidate_dormant'
  out.append({'provider':k[0],'account':k[1],'grant':g[2],'principal':x['principal'],'role':x['role'],'state':state,'account_issues':account})
 return {'window_start':cut.isoformat(),'results':sorted(out,key=lambda x:(x['provider'],x['account'],x['grant'])),'counts':dict(sorted(Counter(x['state'] for x in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='EntitlementWindow | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(review(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,OverflowError,RecursionError) as e:print('EntitlementWindow:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
