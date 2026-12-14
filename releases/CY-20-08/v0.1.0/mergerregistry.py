import argparse,json,re,sys
from datetime import date
def compare(d):
 if not isinstance(d,dict) or set(d)!={'primary','incoming','decisions'}:raise ValueError('expected primary, incoming and decisions')
 def tag(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def hostname(s):
  if not isinstance(s,str) or len(s)>253 or '.' not in s or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',a) for a in s.lower().split('.')):raise ValueError('invalid DNS name')
  return s.lower()
 def table(k,fields):
  records=d[k];out={}
  if not isinstance(records,list) or len(records)>50000:raise ValueError('invalid inventory size')
  for r in records:
   if not isinstance(r,dict) or set(r)!=fields:raise ValueError('invalid row fields')
   name=hostname(r['domain'])
   if name in out:raise ValueError('duplicate domain record')
   out[name]=r
  return out
 p=table('primary',{'domain','owner','service'})
 q=table('incoming',{'domain','owner','service'})
 w=table('decisions',{'domain','primary_owner','incoming_owner','target_owner','approved_by','expires'})
 for r in list(p.values())+list(q.values()):
  if not all(tag(r[k]) for k in ('owner','service')):raise ValueError('invalid service or owner')
 for k,v in w.items():
  if k not in p or k not in q or not all(tag(v[i]) for i in ('primary_owner','incoming_owner','target_owner','approved_by')) or not isinstance(v['expires'],str) or not re.fullmatch(r'\d\d\d\d-\d\d-\d\d',v['expires']):raise ValueError('invalid collision decision')
  date.fromisoformat(v['expires'])
 out=[];counts={}
 for k in sorted(p.keys()|q.keys()):
  before=p.get(k);incoming=q.get(k);dec=w.get(k);target=None
  if before is None:state='incoming_only'
  elif incoming is None:state='primary_only'
  elif (before['owner'],before['service'])==(incoming['owner'],incoming['service']):state='shared_match'
  elif dec and (dec['primary_owner'],dec['incoming_owner'])==(before['owner'],incoming['owner']):state='decision_matches';target=dec['target_owner']
  elif dec:state='decision_stale'
  else:state='unresolved_collision'
  counts[state]=counts.get(state,0)+1
  out.append({'domain':k,'state':state,'primary_owner':before['owner'] if before else None,'incoming_owner':incoming['owner'] if incoming else None,'service_changed':bool(before and incoming and before['service']!=incoming['service']),'target_owner':target,'decision_expires':dec['expires'] if target else None})
 return {'domains':out,'counts':dict(sorted(counts.items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='MergerRegistry | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(compare(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('MergerRegistry:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
