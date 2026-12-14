import argparse,hashlib,json,re,sys
def stable(origin,parts):
 return hashlib.sha256(json.dumps([origin,*parts],separators=(',',':')).encode()).hexdigest()
def bridge(d):
 if not isinstance(d,dict) or set(d)!={'dispatch','renewal','known'}:raise ValueError('expected dispatch, renewal, known')
 disp,wr,prior=(d[k] for k in ('dispatch','renewal','known'))
 if not isinstance(disp,dict) or not isinstance(wr,dict) or not isinstance(disp.get('work'),list) or not isinstance(wr.get('tasks'),list) or not isinstance(prior,list) or any(len(a)>50000 for a in (disp['work'],wr['tasks'],prior)):raise ValueError('invalid result arrays')
 def token(x,maximum=180):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._/-]{1,'+str(maximum)+'}',x))
 current={};old={}
 def add(origin,parts,owner,priority):
  if any(not token(x) for x in parts) or (owner is not None and not token(owner)):raise ValueError('invalid action identity')
  k=stable(origin,parts)
  if k in current:raise ValueError('duplicate current action')
  current[k]={'key':k,'source':origin,'subject':parts,'owner':owner,'priority':priority}
 for r in disp['work']:
  if not isinstance(r,dict) or set(r)!={'control','asset','issue','owner','due','state','observations'} or r['state'] not in ('assigned','overdue','unassigned') or type(r['observations']) is not int or r['observations']<=0:raise ValueError('invalid ControlDispatch work')
  add('dispatch',[r['control'],r['asset'],r['issue']],r['owner'],{'overdue':0,'unassigned':1,'assigned':2}[r['state']])
 for r in wr['tasks']:
  if not isinstance(r,dict) or set(r)!={'reason','identity','credential','days_to_expiry'} or (r['credential'] is not None and not token(r['credential'])):raise ValueError('invalid WorkloadRenewal task')
  parts=[r['reason'],r['identity']]+([r['credential']] if r['credential'] is not None else [])
  add('renewal',parts,None,0 if r['reason'] in ('orphaned_credential','expired','credential_active_identity_disabled') else 1)
 for a in prior:
  if not isinstance(a,dict) or set(a)!={'key','ticket','state'} or not isinstance(a['key'],str) or not re.fullmatch('[a-f0-9]{64}',a['key']) or a['key'] in old or not token(a['ticket']) or a['state'] not in ('open','closed'):raise ValueError('invalid or duplicate known ticket')
  old[a['key']]=a
 activities=[]
 for k,row in current.items():
  a=old.get(k);status='create' if a is None else ('review_reopen' if a['state']=='closed' else 'refresh_open')
  activities.append({**row,'proposal':status,'ticket':a['ticket'] if a else None})
 return {'review_queue':sorted(activities,key=lambda x:(x['priority'],x['key'])),'missing_open_review':[old[k]['ticket'] for k in sorted(old.keys()-current.keys()) if old[k]['state']=='open']}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='QueueBridge | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(bridge(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('QueueBridge:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
