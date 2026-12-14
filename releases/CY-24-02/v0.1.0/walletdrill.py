import argparse,hmac,json,re,sys
from collections import Counter
from datetime import date
def readiness(d):
 if not isinstance(d,dict) or set(d)!={'as_of','policies','drills'}:raise ValueError('invalid readiness export')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def sha(s):return isinstance(s,str) and bool(re.fullmatch('[a-f0-9]{64}',s))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 now=day(d['as_of']);ps={};known=set();reconciled={};receipts=set()
 if any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('policies','drills')):raise ValueError('invalid array limit')
 for p in d['policies']:
  if not isinstance(p,dict) or set(p)!={'wallet','current_revision','public_metadata_sha256','max_age_days','owner','minimum_reviewers'} or any(not tok(p[k]) for k in ('wallet','current_revision','owner')) or not sha(p['public_metadata_sha256']) or p['wallet'] in ps or type(p['max_age_days']) is not int or not 1<=p['max_age_days']<=3650 or type(p['minimum_reviewers']) is not int or not 1<=p['minimum_reviewers']<=10:raise ValueError('invalid wallet drill policy')
  ps[p['wallet']]=p
 for r in d['drills']:
  if not isinstance(r,dict) or set(r)!={'wallet','revision','public_metadata_sha256','observed','receipt','method','result','reviewers'} or any(not tok(r[k]) for k in ('wallet','revision','receipt')) or r['wallet'] not in ps or r['receipt'] in receipts or not sha(r['public_metadata_sha256']) or r['method'] not in ('read_only_dry_run','tabletop') or r['result'] not in ('verified','failed','aborted') or not isinstance(r['reviewers'],list) or len(r['reviewers'])>10 or any(not tok(x) for x in r['reviewers']) or len(set(r['reviewers']))!=len(r['reviewers']):raise ValueError('invalid drill receipt')
  receipts.add(r['receipt']);t=day(r['observed']);event=(r['wallet'],r['revision'],t)
  if t>now or event in known:raise ValueError('future or ambiguous drill receipt')
  known.add(event);p=ps[r['wallet']]
  if r['revision']!=p['current_revision']:continue
  prev=reconciled.get(r['wallet'])
  if prev is None or t>prev[0]:reconciled[r['wallet']]=(t,r)
 out=[]
 for k,p in sorted(ps.items()):
  current=reconciled.get(k);notes=[]
  if current is None:notes.append('current_revision_drill_missing')
  else:
   t,r=current
   if (now-t).days>p['max_age_days']:notes.append('drill_expired')
   if not hmac.compare_digest(r['public_metadata_sha256'],p['public_metadata_sha256']):notes.append('public_metadata_changed')
   if r['method']!='read_only_dry_run':notes.append('tabletop_only')
   if r['result']!='verified':notes.append('drill_'+r['result'])
   if len(set(r['reviewers'])-{p['owner']})<p['minimum_reviewers']:notes.append('independent_reviewers_missing')
  out.append({'wallet':k,'revision':p['current_revision'],'owner':p['owner'],'receipt':current[1]['receipt'] if current else None,'readiness':'all_recorded_checks_met' if not notes else 'review','issues':notes})
 return {'wallets':out,'counts':dict(sorted(Counter(x['readiness'] for x in out).items()))}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='WalletDrill | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(readiness(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('WalletDrill:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
