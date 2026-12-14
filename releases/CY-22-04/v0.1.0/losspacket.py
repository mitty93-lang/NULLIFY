import argparse,json,re,sys
from collections import defaultdict
def assemble(d):
 if not isinstance(d,dict) or set(d)!={'invoices','allocations'}:raise ValueError('expected invoices and allocations')
 def token(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def cash(n):return type(n) is int and 0<n<=10**13
 keys=set();invoices={};by=defaultdict(int);claim=defaultdict(int)
 for name in d:
  if not isinstance(d[name],list) or len(d[name])>50000:raise ValueError('invalid inventory size')
 for r in d['invoices']:
  if not isinstance(r,dict) or set(r)!={'id','currency','amount_minor','evidence'} or not token(r['id']) or not token(r['evidence']) or r['id'] in invoices or not isinstance(r['currency'],str) or not re.fullmatch('[A-Z]{3}',r['currency']) or not cash(r['amount_minor']):raise ValueError('invalid or duplicate invoice')
  invoices[r['id']]=r
 for r in d['allocations']:
  if not isinstance(r,dict) or set(r)!={'id','invoice','category','amount_minor'} or any(not token(r[k]) for k in ('id','invoice','category')) or r['id'] in keys or not cash(r['amount_minor']) or r['invoice'] not in invoices:raise ValueError('invalid allocation or unknown invoice')
  keys.add(r['id']);iv=invoices[r['invoice']];by[r['invoice']]+=r['amount_minor']
  if by[r['invoice']]>iv['amount_minor']:raise ValueError('allocated total exceeds invoice')
  claim[iv['currency'],r['category']]+=r['amount_minor']
 out=[]
 for k,r in sorted(invoices.items()):
  out.append({'invoice':k,'currency':r['currency'],'evidence':r['evidence'],'allocated_minor':by[k],'unallocated_minor':r['amount_minor']-by[k]})
 return {'invoices':out,'totals':[{'currency':c,'category':a,'allocated_minor':v} for (c,a),v in sorted(claim.items())]}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='LossPacket | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(assemble(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('LossPacket:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
