import argparse,json,re,sys
from collections import defaultdict
def create(d):
 if not isinstance(d,dict) or set(d)!={'restart','costs','coordination'}:raise ValueError('expected restart, costs and coordination')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def arr(x):
  if not isinstance(x,list) or len(x)>50000:raise ValueError('invalid row list')
  return x
 r,c,j=(d[k] for k in ('restart','costs','coordination'));services={};invoices={};assigned=set();owners={};used_ref=set()
 if not isinstance(r,dict) or not isinstance(c,dict) or not isinstance(r.get('blocked'),dict):raise ValueError('invalid upstream reports')
 for w,items in enumerate(arr(r.get('waves')),1):
  for z in arr(items):
   if not tok(z) or z in services:raise ValueError('duplicate or invalid service in restart waves')
   services[z]=('planned',w)
 if type(r.get('planned_services')) is not int or r['planned_services']!=len(services):raise ValueError('restart total mismatch')
 for z,x in r['blocked'].items():
  if not tok(z) or z in services or not isinstance(x,dict):raise ValueError('invalid blocked service')
  services[z]=('held',None)
 for i in arr(c.get('invoices')):
  if not isinstance(i,dict) or set(i)!={'invoice','currency','evidence','allocated_minor','unallocated_minor'} or any(not tok(i[k]) for k in ('invoice','evidence')) or i['invoice'] in invoices or not isinstance(i['currency'],str) or not re.fullmatch('[A-Z]{3}',i['currency']) or any(type(i[k]) is not int or not 0<=i[k]<=10**13 for k in ('allocated_minor','unallocated_minor')):raise ValueError('invalid invoice evidence')
  invoices[i['invoice']]=i
 for a in arr(j):
  if not isinstance(a,dict) or set(a)!={'service','owner','coordination_ref','invoice_ids'} or not tok(a['service']) or a['service'] not in services or a['service'] in owners or not tok(a['owner']) or (a['coordination_ref'] is not None and not tok(a['coordination_ref'])):raise ValueError('invalid or duplicate coordination record')
  k=a['service'];ref=a['coordination_ref']
  if ref is not None and ref in used_ref:raise ValueError('duplicate coordination reference')
  if ref is not None:used_ref.add(ref)
  for x in arr(a['invoice_ids']):
   if not tok(x) or x not in invoices or x in assigned:raise ValueError('unknown or multiply assigned invoice')
   assigned.add(x)
  owners[k]=a
 out=[]
 for k,(state,w) in sorted(services.items()):
  m=owners.get(k);totals=defaultdict(int);proof=[]
  if m:
   for x in sorted(m['invoice_ids']):
    i=invoices[x];totals[i['currency']]+=i['allocated_minor'];proof.append(i['evidence'])
  out.append({'service':k,'restart_state':state,'restart_wave':w,'coordination_owner':m['owner'] if m else None,'coordination_ref':m['coordination_ref'] if m else None,'allocated_minor_by_currency':dict(sorted(totals.items())),'evidence_refs':proof,'review':(['held_service'] if state=='held' else [])+(['no_coordination_owner'] if not m else [])+(['no_coordination_reference'] if m and m['coordination_ref'] is None else [])})
 return {'services':out,'unassigned_invoice_ids':sorted(invoices.keys()-assigned)}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='RecoveryBrief | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(create(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('RecoveryBrief:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
