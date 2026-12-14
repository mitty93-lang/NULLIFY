import argparse,csv,hashlib,io,json,re,sys
from collections import Counter
VOLUME={'encryption_unknown','not_encrypted','backup_not_observed','backup_stale'}
TRAINING={'overdue','pending','not_passed','passed_after_due','passed_on_time','unscheduled_capacity','unscheduled_no_availability'}
def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
def count(x):return type(x) is int and 0<=x<=1000000000
def assert_rows(r,limit=50000):
 if not isinstance(r,list) or len(r)>limit:raise ValueError('invalid report rows')
 return r
def canon(d):return json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def summary(source,r):
 if not isinstance(r,dict):raise ValueError('invalid report object')
 if source=='feedgrid':
  if len(r)>200:raise ValueError('feed limit exceeded')
  c=Counter(feeds=len(r))
  for k,x in r.items():
   if not tok(k) or not isinstance(x,dict) or set(x)!={'observed','missing'} or not count(x['observed']):raise ValueError('invalid hourly feed report')
   missing=assert_rows(x['missing'],744)
   if x['observed']+len(missing)>744 or any(not isinstance(z,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:00:00Z',z) for z in missing) or len(set(missing))!=len(missing):raise ValueError('invalid missing hourly receipts')
   c.update(observed_hours=x['observed'],missing_hours=len(missing),feeds_with_missing=int(bool(missing)))
  return dict(c)
 if source=='volumecover':
  if set(r)!={'as_of','volumes_checked','volumes_to_review','issue_counts','volumes'} or not isinstance(r['as_of'],str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',r['as_of']) or not isinstance(r['issue_counts'],dict) or any(k not in VOLUME or not count(v) for k,v in r['issue_counts'].items()) or not count(r['volumes_to_review']) or not count(r['volumes_checked']):raise ValueError('invalid volume summary')
  c=Counter();seen=set();rows=assert_rows(r['volumes']);issues_rank=0
  for x in rows:
   if not isinstance(x,dict) or set(x)!={'account','volume','backup_age_days','issues'} or any(not tok(x[k]) for k in ('account','volume')) or (x['backup_age_days'] is not None and not count(x['backup_age_days'])):raise ValueError('invalid volume record')
   key=x['account'],x['volume'];issues=assert_rows(x['issues'],4)
   if key in seen or any(not isinstance(i,str) or i not in VOLUME for i in issues) or len(set(issues))!=len(issues):raise ValueError('duplicate volume or issue')
   seen.add(key);c.update(issues);issues_rank+=bool(issues)
  if len(rows)!=r['volumes_checked'] or issues_rank!=r['volumes_to_review'] or dict(c)!=r['issue_counts']:raise ValueError('volume report totals mismatch')
  return {'volumes_checked':len(rows),'volumes_to_review':issues_rank,**c}
 if source=='trainingreceipt':
  if set(r)!={'people','counts','out_of_roster_records'} or not isinstance(r['counts'],dict) or any(k not in TRAINING or not count(v) for k,v in r['counts'].items()):raise ValueError('invalid training report')
  c=Counter();seen=set();orphans=set()
  for x in assert_rows(r['people']):
   if not isinstance(x,dict) or set(x)!={'person','session','state','result_id'} or not tok(x['person']) or x['person'] in seen or not isinstance(x['state'],str) or x['state'] not in TRAINING or any(x[k] is not None and not tok(x[k]) for k in ('session','result_id')):raise ValueError('invalid learner row')
   seen.add(x['person']);c[x['state']]+=1
  for x in assert_rows(r['out_of_roster_records']):
   if not isinstance(x,dict) or set(x)!={'record','reason'} or not tok(x['record']) or x['record'] in orphans or x['reason'] not in ('not_assigned','different_session'):raise ValueError('invalid non-roster receipt')
   orphans.add(x['record'])
  if dict(c)!=r['counts']:raise ValueError('training report totals mismatch')
  return {'people_reconciled':len(seen),'outside_roster':len(orphans),**c}
 raise ValueError('unsupported evidence source')
def adapt(d):
 if not isinstance(d,dict) or set(d)!={'reports'}:raise ValueError('expected reports')
 out=[];seen=set()
 for x in assert_rows(d['reports'],500):
  if not isinstance(x,dict) or set(x)!={'report_key','source','report'} or not tok(x['report_key']) or x['report_key'] in seen or not isinstance(x['source'],str):raise ValueError('invalid or duplicate report key')
  key=x['report_key'];source=x['source'];seen.add(key);metrics=summary(source,x['report'])
  out.append({'report_key':key,'source':source,'report_sha256':hashlib.sha256(canon(x['report'])).hexdigest(),'metrics':dict(sorted(metrics.items()))})
 return {'schema':'EvidencePort-v1','reports':sorted(out,key=lambda x:x['report_key'])}
def table(r):
 out=io.StringIO(newline='');w=csv.writer(out,lineterminator='\r\n')
 w.writerow(['report_key','source','report_sha256','metric','count'])
 for x in r['reports']:
  k=x['report_key'];k="'"+k if k.startswith('-') else k
  for name,value in x['metrics'].items():w.writerow([k,x['source'],x['report_sha256'],name,value])
 return out.getvalue().encode('utf-8')
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='EvidencePort | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');p.add_argument('--format',choices=['json','csv'],default='json');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  o=adapt(json.loads(b.decode(),object_pairs_hook=unique))
  if a.format=='csv':sys.stdout.buffer.write(table(o))
  else:print(json.dumps(o,indent=2))
  return 0
 except (ValueError,OSError,RecursionError) as e:print('EvidencePort:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
