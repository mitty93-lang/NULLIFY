import argparse,json,sys,re
from datetime import date
from collections import Counter
def reconcile(d):
 if not isinstance(d,dict) or set(d)!={'as_of','bulletins','acknowledgments'}:raise ValueError('expected as_of, bulletins and acknowledgments')
 def day(x):
  if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected ISO date')
  return date.fromisoformat(x)
 def token(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9_./:-]{1,100}',x))
 def rev(x):return type(x) is int and 1<=x<=1000000
 today=day(d['as_of']);versions={};acks={};current={}
 for k in ('bulletins','acknowledgments'):
  if not isinstance(d[k],list) or len(d[k])>50000:raise ValueError('invalid record array')
 for r in d['bulletins']:
  if not isinstance(r,dict) or set(r)!={'publisher','notice','revision','issued','status','action_ref'} or any(not token(r[k]) for k in ('publisher','notice','action_ref')) or not rev(r['revision']) or r['status'] not in ('active','withdrawn'):raise ValueError('invalid bulletin')
  v=(r['publisher'],r['notice'],r['revision']);issued=day(r['issued'])
  if issued>today or (v in versions and versions[v]!=r):raise ValueError('future issue date or conflicting version')
  versions[v]=r
 dates={}
 for (pub,n,v),r in sorted(versions.items()):
  key=(pub,n)
  if key in dates and r['issued']<dates[key]:raise ValueError('revision has a decreasing issue date')
  dates[key]=r['issued'];current[key]=r
 for r in d['acknowledgments']:
  if not isinstance(r,dict) or set(r)!={'publisher','notice','revision','recorded'} or any(not token(r[k]) for k in ('publisher','notice')) or not rev(r['revision']):raise ValueError('invalid acknowledgment')
  k=(r['publisher'],r['notice']);v=(*k,r['revision']);at=day(r['recorded'])
  if k in acks or v not in versions or at>today or at<day(versions[v]['issued']):raise ValueError('duplicate or ungrounded acknowledgment')
  acks[k]=r['revision']
 out=[]
 for (pub,n),r in sorted(current.items()):
  seen=acks.get((pub,n));v=r['revision']
  if r['status']=='withdrawn':state='withdrawn'
  elif seen is None:state='new'
  elif seen<v:state='changed'
  else:state='acknowledged'
  out.append({'publisher':pub,'notice':n,'revision':v,'previously_acknowledged':seen,'state':state,'action_ref':r['action_ref'] if state in ('new','changed') else None})
 return {'notices':out,'totals':dict(sorted(Counter(x['state'] for x in out).items()))}
def unique(p):
 o={}
 for k,v in p:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 a=argparse.ArgumentParser(description='BulletinQueue | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');a.add_argument('input');p=a.parse_args()
 try:
  with open(p.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(reconcile(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('BulletinQueue:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
