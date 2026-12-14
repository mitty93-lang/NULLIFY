import argparse,json,re,sys
from datetime import datetime
from collections import defaultdict
STATES={'investigating':'We are investigating the reported service interruption.','identified':'We have identified the operational issue and are working on recovery.','monitoring':'Recovery steps have been applied. We are monitoring the service before closing the incident.','resolved':'Service operation has been reviewed and marked restored.'}
IMPACT={'not_yet_assessed':'Customer impact is still being assessed.','degraded':'Some service functions may be slower or unavailable.','unavailable':'The service is currently unavailable.','restored':'Service availability has been restored.'}
STAGES={'investigating':{'identified','monitoring','resolved'},'identified':{'investigating','monitoring','resolved'},'monitoring':{'identified','investigating','resolved'},'resolved':{'investigating'}}
def make(d):
 if not isinstance(d,dict) or set(d)!={'as_of','services','records'}:raise ValueError('invalid release metadata')
 def token(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,64}',x))
 def stamp(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('UTC time with seconds required')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 now=stamp(d['as_of']);services=d['services'];records=d['records']
 if not isinstance(services,list) or not isinstance(records,list) or len(services)>2000 or len(records)>20000:raise ValueError('invalid record arrays')
 names={};seen=set();groups=defaultdict(list)
 for x in services:
  if not isinstance(x,dict) or set(x)!={'id','public_label'} or not token(x['id']) or x['id'] in names or not isinstance(x['public_label'],str) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9 _.-]{0,79}',x['public_label']):raise ValueError('invalid or duplicate service')
  names[x['id']]=x['public_label']
 for r in records:
  if not isinstance(r,dict) or set(r)!={'receipt','case','service','observed','stage','impact','approved_for_public','next_update'} or any(not token(r[k]) for k in ('receipt','case','service')) or r['receipt'] in seen or r['service'] not in names or not isinstance(r['stage'],str) or r['stage'] not in STATES or not isinstance(r['impact'],str) or r['impact'] not in IMPACT or type(r['approved_for_public']) is not bool:raise ValueError('invalid or duplicate receipt')
  if (r['stage']=='resolved')!=(r['impact']=='restored'):raise ValueError('stage and impact disagree')
  t=stamp(r['observed']);n=stamp(r['next_update']) if r['next_update'] is not None else None
  if t>now or (n is not None and n<=t) or (r['stage']=='resolved' and n is not None):raise ValueError('invalid observation or next-update time')
  seen.add(r['receipt']);groups[r['case']].append((t,r['receipt'],r,n))
 public=[];blocked=[]
 for k,rows in sorted(groups.items()):
  previous=None;service=None
  for t,_,r,n in sorted(rows):
   if previous is not None:
    old,prior=previous
    if t==old or service!=r['service'] or (r['stage']!=prior and r['stage'] not in STAGES[prior]):raise ValueError('inconsistent chronology')
   service=r['service'];previous=(t,r['stage'])
  t,_,r,n=max(rows)
  if not r['approved_for_public']:blocked.append({'case':k,'reason':'latest_receipt_not_approved'});continue
  public.append({'service':names[service],'stage':r['stage'],'observed_utc':r['observed'],'message':STATES[r['stage']]+' '+IMPACT[r['impact']],'next_update_utc':r['next_update'] if n and n>now else None,'update_due':bool(n and n<=now)})
 return {'public_preview':public,'internal_holds':blocked}
def text_preview(result):
 lines=[]
 for x in result['public_preview']:
  lines.extend([x['service']+' | '+x['stage'].upper(),x['observed_utc'],x['message']])
  if x['next_update_utc']:lines.append('Next update: '+x['next_update_utc'])
  lines.append('')
 return '\n'.join(lines)
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='StatusPack | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');p.add_argument('--format',choices=['json','text'],default='json');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  out=make(json.loads(b.decode(),object_pairs_hook=unique))
  print(json.dumps(out,indent=2) if a.format=='json' else text_preview(out));return 0
 except (OSError,ValueError,RecursionError) as e:print('StatusPack:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
