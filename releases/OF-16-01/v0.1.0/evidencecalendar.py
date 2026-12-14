import argparse,hashlib,json,re,sys
from datetime import date,timedelta
def schedule(d):
 if not isinstance(d,dict) or set(d)!={'as_of','calendar_id','horizon_days','controls'}:raise ValueError('invalid schedule shape')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def day(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected ISO date')
  return date.fromisoformat(x)
 now=day(d['as_of']);n=d['horizon_days'];cid=d['calendar_id'];controls=d['controls']
 if type(n) is not int or not 0<=n<=366 or not tok(cid) or not isinstance(controls,list) or len(controls)>10000:raise ValueError('invalid calendar or bounds')
 end=now+timedelta(days=n);seen=set();items=[]
 for r in controls:
  if not isinstance(r,dict) or set(r)!={'control','owner','opening_due','cadence_days','last_review'} or any(not tok(r[k]) for k in ('control','owner')) or r['control'] in seen or type(r['cadence_days']) is not int or not 1<=r['cadence_days']<=3660:raise ValueError('invalid or duplicate control')
  seen.add(r['control']);opening=day(r['opening_due']);last=day(r['last_review']) if r['last_review'] is not None else None
  if last is not None and last>now:raise ValueError('last verified review occurs after as_of')
  due=max(opening,last+timedelta(days=r['cadence_days'])) if last is not None else opening
  if due>end:continue
  value=due.isoformat()
  uid=hashlib.sha256((cid+'\0'+r['control']+'\0'+value).encode()).hexdigest()+'@nullify.invalid'
  items.append({'control':r['control'],'owner':r['owner'],'due':value,'uid':uid,'state':'overdue' if due<now else ('today' if due==now else 'upcoming')})
 return {'as_of':d['as_of'],'calendar_id':cid,'tasks':sorted(items,key=lambda x:(x['due'],x['control']))}
def calendar(out):
 def folded(s):
  return '\r\n '.join([s[:75]]+[s[k:k+74] for k in range(75,len(s),74)])
 stamp=out['as_of'].replace('-','')+'T000000Z'
 lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Synthicsoft Labs LLC//EvidenceCalendar 0.1.0//EN','CALSCALE:GREGORIAN']
 for x in out['tasks']:
  lines.extend(['BEGIN:VTODO','UID:'+x['uid'],'DTSTAMP:'+stamp,'DUE;VALUE=DATE:'+x['due'].replace('-',''),'SUMMARY:Evidence review '+x['control'],'DESCRIPTION:Recorded owner '+x['owner'],'STATUS:NEEDS-ACTION','END:VTODO'])
 lines.append('END:VCALENDAR')
 return ('\r\n'.join(folded(x) for x in lines)+'\r\n').encode('ascii')
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='EvidenceCalendar | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');p.add_argument('--format',choices=['json','ics'],default='json');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  r=schedule(json.loads(b.decode(),object_pairs_hook=unique))
  if a.format=='ics':sys.stdout.buffer.write(calendar(r))
  else: print(json.dumps(r,indent=2))
  return 0
 except (OSError,ValueError,OverflowError,RecursionError) as e:print('EvidenceCalendar:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
