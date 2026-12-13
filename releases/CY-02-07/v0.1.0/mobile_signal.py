# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
LEVELS=('critical','high','medium','low')
TYPES=('device_integrity','untrusted_install','malicious_profile','agent_disabled')
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',x):raise ValueError('invalid opaque identifier')
 return x
def ts(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(x)
def fields(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected '+f)
def triage(x,asof):
 now=ts(asof);fields(x,'devices alerts expires_hours')
 age=x['expires_hours']
 if type(age) is not int or not 1<=age<=720:raise ValueError('expires_hours must be integer 1–720')
 if any(not isinstance(x[k],list) or len(x[k])>100000 for k in ('devices','alerts')):raise ValueError('invalid collection size')
 inventory={}; ids=set(); batches={};unmapped=set()
 for r in x['devices']:
  fields(r,'id owner');k=label(r['id'])
  if k in inventory:raise ValueError('duplicate device')
  inventory[k]=label(r['owner'])
 for r in x['alerts']:
  fields(r,'id device episode kind severity state observed')
  k=label(r['device']);episode=label(r['episode']);i=label(r['id']);when=ts(r['observed'])
  if i in ids or r['kind'] not in TYPES or r['severity'] not in LEVELS or r['state'] not in ('open','closed') or when>now:raise ValueError('invalid or duplicate alert')
  ids.add(i)
  if k not in inventory:unmapped.add(i);continue
  batches.setdefault((k,episode),[]).append((when,i,r))
 rows=[];tot={s:0 for s in ('active','stale','closed','conflicting')}
 for (k,e),group in sorted(batches.items()):
  latest=max(t for t,_,_ in group)
  same=[(i,r) for t,i,r in group if t==latest]
  sig={(r['kind'],r['severity'],r['state']) for _,r in same}
  kinds={r['kind'] for _,_,r in group}
  severity=min((r['severity'] for _,r in same),key=LEVELS.index)
  if len(sig)>1 or len(kinds)>1:s='conflicting'
  elif same[0][1]['state']=='closed':s='closed'
  elif now-latest>dt.timedelta(hours=age):s='stale'
  else:s='active'
  tot[s]+=1
  rows.append(dict(device=k,episode=e,owner=inventory[k],status=s,severity=severity,types=sorted(kinds),last_observed=latest.isoformat().replace('+00:00','Z'),current_alert_ids=sorted(i for i,_ in same)))
 rows.sort(key=lambda r:(('conflicting','active','stale','closed').index(r['status']),LEVELS.index(r['severity']),r['last_observed'],r['device'],r['episode']))
 return dict(as_of=asof,episodes=rows,counts=tot,unmatched_alert_ids=sorted(unmapped))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Prioritize triage for offline mobile security alerts');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-review',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  o=triage(parse(raw),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_review and (bool(o['unmatched_alert_ids']) or any(o['counts'][k] for k in ('active','stale','conflicting'))))
if __name__=='__main__':raise SystemExit(main())
