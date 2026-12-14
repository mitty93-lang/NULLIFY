import argparse,json,re,sys
from datetime import date
from collections import Counter
def reconcile(d):
 if not isinstance(d,dict) or set(d)!={'as_of','posture','policy','grants'}:raise ValueError('invalid export')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9_.:@/-]{1,120}',s))
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 def scopes(xs):
  if not isinstance(xs,list) or len(xs)>100 or any(not tok(x) for x in xs) or len(set(xs))!=len(xs):raise ValueError('invalid scope list')
  return set(xs)
 def arr(a):
  if not isinstance(a,list) or len(a)>50000:raise ValueError('invalid record array')
  return a
 today=day(d['as_of']);post=d['posture'];tenants={};allow={};out=[];seen=set()
 if not isinstance(post,dict) or post.get('as_of')!=d['as_of']:raise ValueError('posture snapshot date mismatch')
 for a in arr(post.get('tenants')):
  if not isinstance(a,dict) or not tok(a.get('tenant')) or not tok(a.get('owner')) or a['tenant'] in tenants or a.get('status') not in ('ready','stale','missing','review'):raise ValueError('invalid tenant posture')
  tenants[a['tenant']]=a
 for x in arr(d['policy']):
  if not isinstance(x,dict) or set(x)!={'tenant','app','scopes','review_expires'} or any(not tok(x[k]) for k in ('tenant','app')) or x['tenant'] not in tenants:raise ValueError('invalid app policy')
  k=x['tenant'],x['app']
  if k in allow:raise ValueError('duplicate app policy')
  allow[k]=(scopes(x['scopes']),day(x['review_expires']))
 for g in arr(d['grants']):
  if not isinstance(g,dict) or set(g)!={'id','tenant','app','scopes','active'} or any(not tok(g[k]) for k in ('id','tenant','app')) or g['id'] in seen or type(g['active']) is not bool:raise ValueError('invalid grant')
  seen.add(g['id']);s=scopes(g['scopes'])
  if not g['active']:continue
  tenant=tenants.get(g['tenant']);p=allow.get((g['tenant'],g['app']));notes=[];extras=None
  if tenant is None:notes.append('tenant_not_in_posture')
  elif tenant['status']!='ready':notes.append('tenant_posture_'+tenant['status'])
  if p is None:notes.append('app_not_approved')
  else:
   extras=len(s-p[0])
   if extras:notes.append('scopes_outside_approval')
   if p[1]<today:notes.append('review_expired')
  out.append({'grant':g['id'],'tenant':g['tenant'],'app':g['app'],'owner':tenant['owner'] if tenant else None,'unapproved_scope_count':extras,'issues':notes})
 return {'grants':sorted(out,key=lambda x:(not bool(x['issues']),x['tenant'],x['app'],x['grant'])),'issue_counts':dict(sorted(Counter(i for r in out for i in r['issues']).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='ConsentRoster | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(reconcile(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('ConsentRoster:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
