import argparse,json,re,sys
from collections import Counter
def reconcile(d):
 if not isinstance(d,dict) or set(d)!={'registry','clouds'} or not isinstance(d['registry'],list) or not isinstance(d['clouds'],list) or len(d['registry'])>50000 or len(d['clouds'])>32:raise ValueError('invalid inventory')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',s))
 expected={};providers=set();observed=set();out=[]
 for a in d['registry']:
  if not isinstance(a,dict) or set(a)!={'provider','account','owner','environment','logging_required'} or any(not tok(a[k]) for k in ('provider','account','owner','environment')) or type(a['logging_required']) is not bool:raise ValueError('invalid registry account')
  k=a['provider'],a['account']
  if k in expected:raise ValueError('duplicate registry account')
  expected[k]=a
 for x in d['clouds']:
  if not isinstance(x,dict) or set(x)!={'provider','complete','accounts'} or not tok(x['provider']) or x['provider'] in providers or type(x['complete']) is not bool or not isinstance(x['accounts'],list) or len(x['accounts'])>50000:raise ValueError('invalid provider snapshot')
  p=x['provider'];providers.add(p)
  for a in x['accounts']:
   if not isinstance(a,dict) or set(a)!={'account','owner','environment','audit_logging'} or not tok(a['account']) or any(a[k] is not None and not tok(a[k]) for k in ('owner','environment')) or (a['audit_logging'] is not None and type(a['audit_logging']) is not bool):raise ValueError('invalid observed account')
   k=p,a['account']
   if k in observed:raise ValueError('duplicate observed account')
   observed.add(k);issues=[];e=expected.get(k)
   if e is None:issues.append('unregistered')
   else:
    if e['owner']!=a['owner']:issues.append('owner_not_observed' if a['owner'] is None else 'owner_mismatch')
    if e['environment']!=a['environment']:issues.append('environment_not_observed' if a['environment'] is None else 'environment_mismatch')
    if e['logging_required'] and a['audit_logging'] is not True:issues.append('logging_not_observed' if a['audit_logging'] is None else 'logging_disabled')
   out.append({'provider':p,'account':a['account'],'issues':issues})
 full={x['provider']:x['complete'] for x in d['clouds']}
 for p,account in expected.keys()-observed:
  status='provider_snapshot_missing' if p not in full else ('account_not_observed' if full[p] else 'not_evaluable_partial_snapshot')
  out.append({'provider':p,'account':account,'issues':[status]})
 return {'accounts':sorted(out,key=lambda a:(a['provider'],a['account'])),'issue_counts':dict(sorted(Counter(z for a in out for z in a['issues']).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='CloudRoster | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(reconcile(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('CloudRoster:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
