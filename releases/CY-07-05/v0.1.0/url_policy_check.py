# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
from urllib.parse import urlsplit
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def hostname(x):
 if not isinstance(x,str) or not x.isascii() or not 1<=len(x)<=254:raise ValueError('expected ASCII domain')
 x=x.lower().removesuffix('.')
 labels=x.split('.')
 if len(labels)<2 or labels[-1].isdigit() or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',l) for l in labels):raise ValueError('invalid domain')
 return x
def extract(x):
 if not isinstance(x,str) or not 1<=len(x)<=4096 or not x.isascii() or any(not c.isprintable() or c.isspace() for c in x) or '\\' in x:raise ValueError('invalid URL')
 p=urlsplit(x)
 if p.scheme not in ('http','https') or not p.hostname or p.username is not None or p.password is not None or '%' in p.netloc or '[' in p.netloc:raise ValueError('unsupported URL')
 if p.port is not None and not 1<=p.port<=65535:raise ValueError('invalid port')
 return hostname(p.hostname)
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected fields '+k)
def evaluate(d):
 fields(d,'default rules requests')
 if d['default'] not in ('allow','block'):raise ValueError('invalid default decision')
 if not isinstance(d['rules'],list) or len(d['rules'])>25000 or not isinstance(d['requests'],list) or len(d['requests'])>100000:raise ValueError('invalid list size')
 rules={};out=[];seen=set()
 for r in d['rules']:
  fields(r,'host mode decision')
  h=hostname(r['host']);m=r['mode'];a=r['decision']
  if m not in ('exact','subtree') or a not in ('allow','block') or (h,m) in rules:raise ValueError('invalid or duplicate rule')
  rules[h,m]=a
 for r in d['requests']:
  fields(r,'id url');i=r['id']
  if not isinstance(i,str) or not re.fullmatch(r'[a-zA-Z0-9_.-]{1,120}',i) or i in seen:raise ValueError('invalid or duplicate request ID')
  seen.add(i)
  try:h=extract(r['url'])
  except ValueError:
   out.append(dict(id=i,decision='invalid_url',matched=None));continue
  ls=h.split('.');m=None
  if (h,'exact') in rules:m=(h,'exact')
  else:
   for j in range(len(ls)-1):
    k=('.'.join(ls[j:]),'subtree')
    if k in rules:m=k;break
  a=rules[m] if m else d['default'];out.append(dict(id=i,decision=a,matched=None if m is None else dict(host=m[0],mode=m[1])))
 out.sort(key=lambda r:r['id'])
 return dict(requests=out,held=sum(r['decision']!='allow' for r in out))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Rehearse local domain URL decisions without network access');p.add_argument('source');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=evaluate(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not a.report_only and o['held']>0)
if __name__=='__main__':raise SystemExit(main())
