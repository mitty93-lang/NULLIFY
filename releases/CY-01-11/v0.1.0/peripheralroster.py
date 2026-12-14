import argparse,json,re,sys
from collections import Counter
def report(d):
 if not isinstance(d,dict) or set(d)!={'rules','observations'}:raise ValueError('expected rules and observations')
 if any(not isinstance(v,list) or len(v)>50000 for v in d.values()):raise ValueError('invalid input arrays')
 def ident(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',x))
 def hex4(x):return isinstance(x,str) and bool(re.fullmatch('[0-9A-Fa-f]{4}',x))
 def key(r):
  if not hex4(r['vid']) or not hex4(r['pid']):raise ValueError('VID/PID must have four hex digits')
  return r['vid'].lower(),r['pid'].lower()
 rules={}
 for r in d['rules']:
  if not isinstance(r,dict) or set(r)!={'vid','pid','serial','zone','decision'} or (r['serial'] is not None and not ident(r['serial'])) or not ident(r['zone']) or r['decision'] not in ('allow','deny'):raise ValueError('invalid policy rule')
  t=(*key(r),r['zone'],r['serial'])
  if t in rules:raise ValueError('duplicate policy match')
  rules[t]=r['decision']
 seen=set();out=[]
 for r in d['observations']:
  if not isinstance(r,dict) or set(r)!={'host','record','vid','pid','serial','zone'} or (r['serial'] is not None and not ident(r['serial'])) or any(not ident(r[k]) for k in ('host','record','zone')) or (r['host'],r['record']) in seen:raise ValueError('invalid or duplicate observed device')
  seen.add((r['host'],r['record']));base=(*key(r),r['zone']);exact=rules.get((*base,r['serial'])) if r['serial'] is not None else None;class_rule=rules.get((*base,None))
  if exact=='deny' or class_rule=='deny': decision='deny';reason='matching_deny'
  elif exact=='allow':decision='allow';reason='exact_inventory_allow'
  elif class_rule=='allow' and r['serial'] is not None:decision='allow';reason='family_inventory_allow'
  elif class_rule=='allow':decision='review';reason='serial_not_observed'
  else:decision='review';reason='no_matching_rule'
  out.append({'host':r['host'],'record':r['record'],'decision':decision,'reason':reason})
 return {'observations':sorted(out,key=lambda r:(r['host'],r['record'])),'counts':dict(sorted(Counter(r['decision'] for r in out).items()))}
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError('duplicate JSON key')
  out[k]=v
 return out
def main():
 p=argparse.ArgumentParser(description='PeripheralRoster | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(report(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('PeripheralRoster:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
