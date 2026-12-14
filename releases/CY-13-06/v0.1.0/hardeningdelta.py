import argparse,hashlib,json,sys,re,ipaddress
from datetime import date
VOL={'encryption_unknown','not_encrypted','backup_not_observed','backup_stale'}
def read(s):
 if not isinstance(s,dict) or set(s)!={'captured','volume','resolver'}:raise ValueError('invalid snapshot')
 t=s['captured']
 if not isinstance(t,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',t):raise ValueError('invalid capture date')
 t=date.fromisoformat(t); v=s['volume']; r=s['resolver']
 if not isinstance(v,dict) or v.get('as_of')!=s['captured'] or not isinstance(v.get('volumes'),list) or len(v['volumes'])>50000 or type(v.get('volumes_checked')) is not int or v['volumes_checked']!=len(v['volumes']):raise ValueError('invalid VolumeCover report')
 if not isinstance(r,dict) or not isinstance(r.get('devices'),dict) or len(r['devices'])>20000:raise ValueError('invalid ResolverRoster report')
 resource={}
 def label(k):return isinstance(k,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',k))
 for a in v['volumes']:
  if not isinstance(a,dict) or not label(a.get('account')) or not label(a.get('volume')) or not isinstance(a.get('issues'),list) or any(not isinstance(x,str) or x not in VOL for x in a['issues']) or len(set(a['issues']))!=len(a['issues']):raise ValueError('invalid volume row')
  k=('volume',a['account']+'/'+a['volume'])
  if k in resource:raise ValueError('duplicate volume')
  resource[k]=set(a['issues'])
 for k,a in r['devices'].items():
  if not label(k) or not isinstance(a,dict) or a.get('encrypted_transport') not in ('unknown','disabled','observed') or not isinstance(a.get('unapproved'),list) or len(a['unapproved'])>256:raise ValueError('invalid DNS row')
  issues=set()
  for ip in a['unapproved']:
   if not isinstance(ip,str) or '%' in ip:raise ValueError('bad resolver address')
   z=ipaddress.ip_address(ip); issues.add('unapproved_resolver:'+str(z))
  if a['encrypted_transport']!='observed': issues.add('transport_'+a['encrypted_transport'])
  if type(a.get('review')) is not bool or a['review']!=bool(issues):raise ValueError('inconsistent DNS review')
  resource[('resolver',k)]=issues
 return t,resource
def diff(d):
 if not isinstance(d,dict) or set(d)!={'baseline','current'}:raise ValueError('expected baseline and current')
 t0,a=read(d['baseline']);t1,b=read(d['current'])
 if t1<=t0:raise ValueError('current capture must be later')
 def digest(m):
  return hashlib.sha256(json.dumps([[*k,sorted(v)] for k,v in sorted(m.items())],separators=(',',':')).encode()).hexdigest()
 o=[]
 for k in sorted(a.keys()|b.keys()):
  x=a.get(k);y=b.get(k)
  if x==y:continue
  if x is None:state='newly_observed';added=sorted(y);cleared=[]
  elif y is None:state='not_observed';added=[];cleared=[]
  else:state='changed';added=sorted(y-x);cleared=sorted(x-y)
  o.append({'type':k[0],'resource':k[1],'state':state,'new_findings':added,'cleared_findings':cleared})
 return {'baseline':t0.isoformat(),'current':t1.isoformat(),'baseline_state_sha256':digest(a),'current_state_sha256':digest(b),'changes':o}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='HardeningDelta | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(diff(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('HardeningDelta:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
