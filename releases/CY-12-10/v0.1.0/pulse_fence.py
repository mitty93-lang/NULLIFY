# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as d,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def instant(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('timestamp must be UTC YYYY-MM-DDTHH:MM:SSZ')
 return d.datetime.fromisoformat(s)
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',s):raise ValueError('invalid telemetry identifier')
 return s
def count(v,maxval):
 if type(v) is not int or not 0<=v<=maxval:raise ValueError('invalid integral seconds')
 return v
def monitor(x,asof):
 at=instant(asof)
 if not isinstance(x,dict) or set(x)!={'controls','events','future_tolerance_seconds'}:raise ValueError('invalid input fields')
 controls=x['controls'];events=x['events'];tol=count(x['future_tolerance_seconds'],3600)
 if not isinstance(controls,list) or not 1<=len(controls)<=50000:raise ValueError('expected 1–50000 controls')
 if not isinstance(events,list) or len(events)>200000:raise ValueError('expected at most 200000 events')
 index={}
 for r in controls:
  if not isinstance(r,dict) or set(r)!={'id','owner','cadence_seconds','grace_seconds'}:raise ValueError('invalid control fields')
  k=token(r['id']);token(r['owner'])
  if k in index:raise ValueError('duplicate control')
  cadence=count(r['cadence_seconds'],604800);grace=count(r['grace_seconds'],604800)
  if not cadence:raise ValueError('cadence must be positive')
  index[k]=(r,cadence+grace)
 seen={};newest={};future={};foreign=set();dups=0
 for r in events:
  if not isinstance(r,dict) or set(r)!={'control','when','health'}:raise ValueError('invalid event fields')
  k=token(r['control']);tm=instant(r['when']);state=r['health']
  if state not in ('ok','degraded','failed'):raise ValueError('invalid health value')
  key=(k,tm)
  if key in seen:
   if seen[key]!=state:raise ValueError('conflicting telemetry at same control/time')
   dups+=1;continue
  seen[key]=state
  if k not in index:foreign.add(k);continue
  if (tm-at).total_seconds()>tol:
   if k not in future or tm>future[k][0]:future[k]=(tm,r)
  elif k not in newest or tm>newest[k][0]:newest[k]=(tm,r)
 rows=[];counts={v:0 for v in ('fresh','silent','stale','unhealthy','future_clock')}
 for k,(control,threshold) in sorted(index.items()):
  latest=newest.get(k);age=int((at-latest[0]).total_seconds()) if latest else None
  if k in future:reason='future_clock'
  elif latest is None:reason='silent'
  elif age>threshold:reason='stale'
  elif latest[1]['health']!='ok':reason='unhealthy'
  else:reason='fresh'
  counts[reason]+=1
  rows.append(dict(id=k,owner=control['owner'],status=reason,last_event=latest[1]['when'] if latest else None,last_health=latest[1]['health'] if latest else None,age_seconds=age,future_event=future[k][1]['when'] if k in future else None,stale_after_seconds=threshold))
 return dict(as_of=asof,counts=counts,controls=rows,unknown_control_ids=sorted(foreign),duplicate_events=dups)
def parse(raw):
 def pairs(v):
  r={}
  for k,x in v:
   if k in r:raise ValueError('duplicate JSON key')
   r[k]=x
  return r
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Audit coverage and health of exported heartbeats');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  result=monitor(parse(raw),a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(result,sort_keys=True));return int(a.fail_on_issues and (result['counts']['fresh']!=len(result['controls']) or bool(result['unknown_control_ids'])))
if __name__=='__main__':raise SystemExit(main())
