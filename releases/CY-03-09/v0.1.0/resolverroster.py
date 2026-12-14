import argparse,json,sys,ipaddress
def ips(xs):
 if not isinstance(xs,list) or not xs or len(xs)>256 or any(not isinstance(x,str) or '%' in x for x in xs):raise ValueError('invalid address list')
 a=[ipaddress.ip_address(x) for x in xs]
 return {(x.ipv4_mapped or x) if x.version==6 else x for x in a}
def review(d):
 if not isinstance(d,dict) or set(d)!={'approved','devices'} or not isinstance(d['devices'],list) or len(d['devices'])>20000:raise ValueError('invalid export')
 ok=ips(d['approved']);out={}
 for x in d['devices']:
  if not isinstance(x,dict) or set(x)!={'id','servers','encrypted_transport'}:raise ValueError('invalid device row')
  k=x['id'];enc=x['encrypted_transport']
  if not isinstance(k,str) or not k or len(k)>80 or not k.isascii() or any(not(c.isalnum() or c in '-_.') for c in k) or k in out or enc not in ('observed','disabled','unknown'):raise ValueError('invalid or duplicate device or transport')
  servers=ips(x['servers']);diff=servers-ok
  out[k]={'approved_count':len(servers&ok),'unapproved':sorted(map(str,diff)),'encrypted_transport':enc,'review':bool(diff) or enc!='observed'}
 return {'devices':dict(sorted(out.items())),'review_count':sum(x['review'] for x in out.values())}
def unique(p):
 o={}
 for k,v in p:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='ResolverRoster | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(review(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('ResolverRoster:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
