import argparse,json,re,sys
from datetime import date
from collections import Counter
SHAPES={'email_like','uuid_like','international_phone_like','ip_address'}
CLOUD={'unregistered','owner_not_observed','owner_mismatch','environment_not_observed','environment_mismatch','logging_not_observed','logging_disabled','provider_snapshot_missing','account_not_observed','not_evaluable_partial_snapshot'}
def posture(d):
 if not isinstance(d,dict) or set(d)!={'as_of','max_age_days','locations','cloud','scans'}:raise ValueError('invalid fields')
 def token(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',s))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 def arr(x,cap=50000):
  if not isinstance(x,list) or len(x)>cap:raise ValueError('invalid array')
  return x
 now=day(d['as_of']);max_age=d['max_age_days'];c=d['cloud'];loc={};cl={};seen={}
 if type(max_age) is not int or not 0<=max_age<=3650 or not isinstance(c,dict):raise ValueError('invalid age or cloud report')
 for a in arr(c.get('accounts')):
  if not isinstance(a,dict) or set(a)!={'provider','account','issues'} or any(not token(a[k]) for k in ('provider','account')):raise ValueError('invalid cloud account')
  key=a['provider'],a['account'];issues=arr(a['issues'],32)
  if key in cl or any(not isinstance(x,str) or x not in CLOUD for x in issues) or len(set(issues))!=len(issues):raise ValueError('invalid cloud account findings')
  cl[key]=sorted(issues)
 for a in arr(d['locations']):
  if not isinstance(a,dict) or set(a)!={'dataset','provider','account','snapshot'} or any(not token(x) for x in a.values()) or a['dataset'] in loc:raise ValueError('invalid dataset mapping')
  loc[a['dataset']]=a
 for a in arr(d['scans']):
  if not isinstance(a,dict) or set(a)!={'dataset','snapshot','scanned','report'} or not token(a['dataset']) or not token(a['snapshot']) or a['dataset'] not in loc:raise ValueError('invalid scan mapping')
  key=a['dataset'],a['snapshot'];t=day(a['scanned']);r=a['report']
  if key in seen or t>now or not isinstance(r,dict) or set(r)!={'rows','columns','matched_cells'} or type(r['rows']) is not int or not 0<=r['rows']<=100000 or type(r['matched_cells']) is not int:raise ValueError('invalid scan date or report')
  columns=arr(r['columns'],500);total=0
  if not columns:raise ValueError('missing columns')
  for i,col in enumerate(columns,1):
   if not isinstance(col,dict) or set(col)!={'column','shapes'} or type(col['column']) is not int or col['column']!=i or not isinstance(col['shapes'],dict) or any(k not in SHAPES or type(v) is not int or v<1 for k,v in col['shapes'].items()):raise ValueError('invalid scan shape counts')
   matches=sum(col['shapes'].values())
   if matches>r['rows']:raise ValueError('shape counts exceed row total')
   total+=matches
  if total!=r['matched_cells']:raise ValueError('matched cell total mismatch')
  seen[key]=(t,total)
 out=[]
 for k,a in sorted(loc.items()):
  match=seen.get((k,a['snapshot']));issues=cl.get((a['provider'],a['account']),['account_evidence_missing'])
  state='missing' if match is None else ('stale' if (now-match[0]).days>max_age else 'current')
  priority='renew_evidence' if state!='current' else ('review_sensitive_location' if match[1] and issues else ('review_posture' if issues else 'no_combined_exception'))
  out.append({'dataset':k,'classification_evidence':state,'shape_matches_present':None if match is None else bool(match[1]),'cloud_issues':issues,'priority':priority})
 return {'datasets':out,'counts':dict(sorted(Counter(r['priority'] for r in out).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='DataShelter | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(posture(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('DataShelter:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
