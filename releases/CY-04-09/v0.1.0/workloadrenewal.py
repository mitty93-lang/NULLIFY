import argparse,json,re,sys
from datetime import date
def govern(d):
 if not isinstance(d,dict) or set(d)!={'as_of','window_days','identities','credentials'}:raise ValueError('invalid export')
 def day(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected ISO date')
  return date.fromisoformat(x)
 def token(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def index(rows,key,fields):
  if not isinstance(rows,list) or len(rows)>50000:raise ValueError('invalid inventory')
  out={}
  for r in rows:
   if not isinstance(r,dict) or set(r)!=fields or not token(r[key]) or r[key] in out:raise ValueError('invalid row or duplicate ID')
   out[r[key]]=r
  return out
 today=day(d['as_of']);window=d['window_days']
 if type(window) is not int or not 0<=window<=366:raise ValueError('invalid expiry window')
 ids=index(d['identities'],'identity',{'identity','owner','enabled'})
 creds=index(d['credentials'],'credential',{'credential','identity','expires','active'})
 counts={k:0 for k in ids};tasks=[]
 def task(kind,identity,credential=None,days=None):
  tasks.append({'reason':kind,'identity':identity,'credential':credential,'days_to_expiry':days})
 for k,r in ids.items():
  if type(r['enabled']) is not bool or (r['owner'] is not None and not token(r['owner'])):raise ValueError('invalid status or owner')
  if r['enabled'] and r['owner'] is None:task('owner_missing',k)
 for key,c in creds.items():
  k=c['identity']
  if not token(k) or type(c['active']) is not bool:raise ValueError('invalid identity link or credential status')
  left=(day(c['expires'])-today).days if c['expires'] is not None else None
  if not c['active']:continue
  if k not in ids:task('orphaned_credential',k,key,left)
  else:
   counts[k]+=1
   if not ids[k]['enabled']:task('credential_active_identity_disabled',k,key,left)
  if left is None:task('expiry_not_recorded',k,key,left)
  elif left<0:task('expired',k,key,left)
  elif left<=window:task('expiring',k,key,left)
 for k in ids:
  if ids[k]['enabled'] and not counts[k]:task('no_active_credential_in_export',k)
 ranks={'orphaned_credential':0,'credential_active_identity_disabled':1,'expired':2,'owner_missing':3,'expiring':4,'expiry_not_recorded':5,'no_active_credential_in_export':6}
 tasks.sort(key=lambda x:(ranks[x['reason']],x['identity'],x['credential'] or ''))
 return {'tasks':tasks,'identities':len(ids),'credential_records':len(creds),'tracked_active_per_identity':dict(sorted(counts.items()))}
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError('duplicate JSON key')
  out[k]=v
 return out
def main():
 p=argparse.ArgumentParser(description='WorkloadRenewal | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(govern(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('WorkloadRenewal:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
