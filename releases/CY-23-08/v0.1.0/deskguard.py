import argparse,json,re,sys
from collections import defaultdict
PAY={'unknown_vendor','unregistered_sender','unregistered_reply','destination_changed','reply_differs'}
def handoff(d):
 if not isinstance(d,dict) or set(d)!={'payments','restorations','links'}:raise ValueError('expected payments, restorations, links')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 p,r,links=(d[k] for k in ('payments','restorations','links'))
 if not isinstance(p,dict) or not isinstance(p.get('requests'),dict) or not isinstance(r,dict) or not isinstance(r.get('cases'),list) or not isinstance(links,list) or any(len(a)>50000 for a in (p['requests'],r['cases'],links)):raise ValueError('invalid upstream reports')
 payments=p['requests'];rest={};mapped={};joined=defaultdict(list);orphan=[]
 for k,v in payments.items():
  if not tok(k) or not isinstance(v,list) or any(not isinstance(a,str) or a not in PAY for a in v) or len(v)!=len(set(v)):raise ValueError('invalid payment comparison')
 for a in r['cases']:
  if not isinstance(a,dict) or set(a)!={'case','state','next_stage','open','access_restoration_seconds','unaccepted'} or not tok(a['case']) or a['case'] in rest or type(a['open']) is not bool or (a['next_stage'] is not None and not tok(a['next_stage'])) or a['open']!=(a['next_stage'] is not None):raise ValueError('invalid account recovery report')
  rest[a['case']]=a
 for link in links:
  if not isinstance(link,dict) or set(link)!={'request','case'} or not tok(link['request']) or not tok(link['case']) or link['request'] in mapped or link['request'] not in payments or link['case'] not in rest:raise ValueError('invalid, duplicate or unknown link')
  mapped[link['request']]=link['case']
 for key,notes in sorted(payments.items()):
  if notes:
   item={'request':key,'signals':sorted(notes)}
   if key in mapped:joined[mapped[key]].append(item)
   else:orphan.append(item)
 queue=[]
 for case,x in sorted(rest.items()):
  hit=joined[case]
  if not x['open'] and not hit:continue
  queue.append({'case':case,'next_recovery_step':x['next_stage'],'payment_review':hit,'priority':'urgent_handoff' if x['open'] and hit else 'single_workstream'})
 queue.sort(key=lambda a:(a['priority']!='urgent_handoff',a['case']))
 return {'cases':queue,'unlinked_payment_reviews':orphan,'summary':{'account_cases':len(queue),'unlinked_payment_requests':len(orphan),'combined_cases':sum(x['priority']=='urgent_handoff' for x in queue)}}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='DeskGuard | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(handoff(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('DeskGuard:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
