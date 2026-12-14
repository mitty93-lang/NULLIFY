import argparse,hashlib,json,re,sys
from datetime import date
def gate(d):
 if not isinstance(d,dict) or set(d)!={'as_of','releases','reviews'}:raise ValueError('invalid artifact export')
 def day(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',s):raise ValueError('expected ISO date')
  return date.fromisoformat(s)
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def sha(x):return isinstance(x,str) and bool(re.fullmatch('[a-f0-9]{64}',x))
 def digest(r):return hashlib.sha256(json.dumps({**r,'uses':sorted(r['uses'])},sort_keys=True,separators=(',',':')).encode()).hexdigest()
 today=day(d['as_of']);releases={};reviews={}
 for k in ('releases','reviews'):
  if not isinstance(d[k],list) or len(d[k])>30000:raise ValueError('invalid record array')
 for r in d['releases']:
  if not isinstance(r,dict) or set(r)!={'model','version','weights_sha256','data_receipt_sha256','eval_sha256','uses'} or any(not tok(r[k]) for k in ('model','version')) or any(not sha(r[k]) for k in ('weights_sha256','data_receipt_sha256','eval_sha256')) or not isinstance(r['uses'],list) or not r['uses'] or len(r['uses'])>100 or any(not tok(x) for x in r['uses']) or len(set(r['uses']))!=len(r['uses']):raise ValueError('invalid model release')
  k=r['model'],r['version']
  if k in releases:raise ValueError('duplicate model version')
  releases[k]=r
 for r in d['reviews']:
  if not isinstance(r,dict) or set(r)!={'model','version','role','manifest_sha256','decision','expires'} or any(not tok(r[k]) for k in ('model','version')) or r['role'] not in ('data_rights','evaluation','release_owner') or r['decision'] not in ('approved','hold') or not sha(r['manifest_sha256']):raise ValueError('invalid review record')
  k=r['model'],r['version'],r['role']
  if k in reviews or k[:2] not in releases:raise ValueError('duplicate or unknown review')
  day(r['expires']);reviews[k]=r
 out=[]
 for (m,v),r in sorted(releases.items()):
  h=digest(r);blocks={}
  for role in ('data_rights','evaluation','release_owner'):
   z=reviews.get((m,v,role))
   if z is None:blocks[role]='missing_review'
   elif z['manifest_sha256']!=h:blocks[role]='manifest_changed'
   elif day(z['expires'])<today:blocks[role]='expired'
   elif z['decision']=='hold':blocks[role]='hold'
  out.append({'model':m,'version':v,'manifest_sha256':h,'outcome':'review_required' if blocks else 'all_reviews_current','blocks':blocks})
 return {'models':out}
def unique(p):
 o={}
 for k,v in p:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='ModelConsent | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(gate(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('ModelConsent:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
