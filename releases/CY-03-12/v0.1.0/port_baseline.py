# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',s):raise ValueError('invalid device or port identifier')
 return s
def vlans(items):
 if not isinstance(items,list) or len(items)>4094:raise ValueError('invalid VLAN list')
 found=0
 for x in items:
  if type(x) is int:lo=hi=x
  elif isinstance(x,str) and re.fullmatch(r'[0-9]{1,4}-[0-9]{1,4}',x):lo,hi=map(int,x.split('-'))
  else:raise ValueError('expected VLAN IDs or N-M ranges')
  if not 1<=lo<=hi<=4094:raise ValueError('invalid VLAN interval')
  found|=((1<<(hi-lo+1))-1)<<(lo-1)
 return found
def compact(mask):
 out=[]
 while mask:
  a=(mask&-mask).bit_length()
  t=mask>>(a-1);width=(t^(t+1)).bit_length()-1
  b=a+width-1
  out.append(str(a) if a==b else f'{a}-{b}')
  mask^=((1<<width)-1)<<(a-1)
 return out
def compare(data):
 if not isinstance(data,dict) or set(data)!={'baseline','observed'}:raise ValueError('expected baseline and observed')
 tables={}
 for kind in ('baseline','observed'):
  rows=data[kind];m={}
  if not isinstance(rows,list) or len(rows)>50000:raise ValueError('invalid inventory size')
  for x in rows:
   if not isinstance(x,dict) or set(x)!={'device','port','mode','vlans','mtu','admin_up'}:raise ValueError('invalid port fields')
   k=token(x['device']),token(x['port']);mode=x['mode'];v=vlans(x['vlans']);mtu=x['mtu'];up=x['admin_up']
   if mode not in ('access','trunk','routed') or type(mtu) is not int or not 576<=mtu<=65535 or type(up) is not bool:raise ValueError('invalid mode, MTU or admin state')
   if (mode=='access' and v.bit_count()!=1) or (mode=='routed' and v!=0):raise ValueError('access needs one VLAN; routed needs none')
   if k in m:raise ValueError('duplicate '+kind+' port')
   m[k]=(mode,v,mtu,up)
  tables[kind]=m
 b,o=tables['baseline'],tables['observed'];result=[]
 for k in sorted(b.keys()|o.keys()):
  e=b.get(k);a=o.get(k)
  if e is None:issues=['unexpected_port']
  elif a is None:issues=['missing_port']
  else:
   issues=[f for i,f in enumerate(('mode','vlans','mtu','admin_up')) if e[i]!=a[i]]
  row=dict(device=k[0],port=k[1],issues=issues)
  if e is not None and a is not None and e[1]!=a[1]:row.update(vlans_missing=compact(e[1]&~a[1]),vlans_added=compact(a[1]&~e[1]))
  result.append(row)
 result.sort(key=lambda x:(not x['issues'],x['device'],x['port']))
 return dict(ports=result,ports_with_drift=sum(bool(x['issues']) for x in result))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Compare an offline port export to an approved configuration baseline');p.add_argument('source');p.add_argument('--fail-on-drift',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=compare(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_drift and out['ports_with_drift']>0)
if __name__=='__main__':raise SystemExit(main())
