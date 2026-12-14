import argparse,json,re,sys
from collections import Counter
from datetime import date
CONTROLS={'volume-encryption','volume-backup','hourly-telemetry'}
VOLUME={'encryption_unknown':'volume-encryption','not_encrypted':'volume-encryption','backup_not_observed':'volume-backup','backup_stale':'volume-backup'}
def triage(d):
 if not isinstance(d,dict) or set(d)!={'as_of','volume','feeds','owners'}:raise ValueError('expected as_of, volume, feeds and owners')
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',s):raise ValueError('expected YYYY-MM-DD')
  return date.fromisoformat(s)
 def label(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9_.-]{1,80}',s))
 now=day(d['as_of']);v,f,o=(d[k] for k in ('volume','feeds','owners'))
 if not isinstance(o,dict) or any(k not in CONTROLS or not isinstance(a,dict) or set(a)!={'owner','due'} or not label(a['owner']) for k,a in o.items()):raise ValueError('invalid control owners')
 dates={k:day(a['due']) for k,a in o.items()}
 if not isinstance(v,dict) or v.get('as_of')!=d['as_of'] or not isinstance(v.get('volumes'),list) or len(v['volumes'])>50000:raise ValueError('VolumeCover report must use the stated as_of')
 seen=set();queue=[]
 def add(control,asset,issue,count=1):
  owner=o.get(control);due=dates.get(control)
  queue.append({'control':control,'asset':asset,'issue':issue,'observations':count,'owner':owner['owner'] if owner else None,'due':due.isoformat() if due else None,'state':'unassigned' if not owner else ('overdue' if due<now else 'assigned')})
 for row in v['volumes']:
  if not isinstance(row,dict) or set(row)!={'account','volume','backup_age_days','issues'} or not label(row['account']) or not label(row['volume']) or not isinstance(row['issues'],list) or any(not isinstance(x,str) or x not in VOLUME for x in row['issues']) or len(set(row['issues']))!=len(row['issues']):raise ValueError('invalid volume result')
  key=(row['account'],row['volume'])
  if key in seen:raise ValueError('duplicate volume result')
  seen.add(key)
  for issue in row['issues']:add(VOLUME[issue],'/'.join(key),issue)
 if type(v.get('volumes_checked')) is not int or v['volumes_checked']!=len(seen) or type(v.get('volumes_to_review')) is not int or v['volumes_to_review']!=sum(bool(r['issues']) for r in v['volumes']):raise ValueError('volume totals do not match rows')
 if not isinstance(f,dict) or len(f)>200:raise ValueError('invalid FeedGrid report')
 for feed,row in f.items():
  if not label(feed) or not isinstance(row,dict) or set(row)!={'observed','missing'} or type(row['observed']) is not int or row['observed']<0 or not isinstance(row['missing'],list) or len(row['missing'])+row['observed']>744:raise ValueError('invalid feed result')
  hours=set()
  for ts in row['missing']:
   if not isinstance(ts,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT(?:[01]\d|2[0-3]):00:00Z',ts) or ts in hours or day(ts[:10])>now:raise ValueError('invalid or duplicate missing hour')
   hours.add(ts)
  if hours:add('hourly-telemetry',feed,'missing_partitions',len(hours))
 levels={'unassigned':0,'overdue':1,'assigned':2}
 queue.sort(key=lambda r:(levels[r['state']],r['due'] or '',r['control'],r['asset'],r['issue']))
 return {'as_of':d['as_of'],'work':queue,'counts':dict(sorted(Counter(r['state'] for r in queue).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='ControlDispatch | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(triage(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('ControlDispatch:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
