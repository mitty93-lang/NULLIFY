import argparse,json,re,sys
def route(d):
 if not isinstance(d,dict) or set(d)!={'runners','jobs'}:raise ValueError('invalid input shape')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,64}',x))
 def labels(x):
  if not isinstance(x,list) or len(x)>32 or any(not tok(y) for y in x) or len(set(x))!=len(x):raise ValueError('invalid or duplicate runner label')
  return frozenset(x)
 def rows(rules,name):
  seen=set();values=d[name]
  if not isinstance(values,list) or len(values)>2000:raise ValueError('too many or invalid rows')
  for r in values:
   if not isinstance(r,dict) or set(r)!=rules or not tok(r['id']) or r['id'] in seen:raise ValueError('invalid or duplicate ID')
   seen.add(r['id']);yield r
 pools=[]; by_label={}
 for r in rows({'id','labels','isolated','ephemeral','enabled','secrets_allowed'},'runners'):
  if any(type(r[k]) is not bool for k in ('isolated','ephemeral','enabled','secrets_allowed')):raise ValueError('runner settings require booleans')
  s=labels(r['labels'])
  if not s:raise ValueError('empty runner labels')
  if r['enabled']:
   i=len(pools);pools.append(r)
   for x in s:by_label.setdefault(x,set()).add(i)
 result={};totals={'unroutable':0,'unsafe_candidate':0,'ready':0}
 for j in rows({'id','labels','trigger','needs_secrets'},'jobs'):
  s=labels(j['labels'])
  if not s or j['trigger'] not in ('trusted','untrusted') or type(j['needs_secrets']) is not bool:raise ValueError('invalid job settings')
  maps=[by_label.get(x,set()) for x in s];matching=set.intersection(*maps);bad={};good=[]
  for i in matching:
   r=pools[i]; reasons=[]
   if j['trigger']=='untrusted':
    if j['needs_secrets']:reasons.append('untrusted_job_requests_secrets')
    if not r['isolated']:reasons.append('untrusted_job_not_isolated')
    if not r['ephemeral']:reasons.append('untrusted_job_reuses_runner')
    if r['secrets_allowed']:reasons.append('untrusted_job_matches_secret_enabled_runner')
   elif j['needs_secrets'] and not r['secrets_allowed']:reasons.append('required_secret_access_unavailable')
   if reasons:bad[r['id']]=reasons
   else:good.append(r['id'])
  state='unroutable' if not matching else ('unsafe_candidate' if bad else 'ready')
  totals[state]+=1;result[j['id']]={'state':state,'eligible_safe_candidates':sorted(good),'incompatible_candidates':dict(sorted(bad.items()))}
 return {'jobs':dict(sorted(result.items())), 'totals':totals}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='RunnerLane | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(route(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('RunnerLane:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
