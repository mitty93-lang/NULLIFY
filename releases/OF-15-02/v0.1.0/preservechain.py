import argparse,hashlib,hmac,json,re,sys
from datetime import datetime
ZERO='0'*64
def sha(s):return isinstance(s,str) and bool(re.fullmatch('[a-f0-9]{64}',s))
def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
def packed(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def prepare(d):
 if not isinstance(d,dict) or set(d)!={'case','events'} or not tok(d['case']) or not isinstance(d['events'],list) or not 1<=len(d['events'])<=50000:raise ValueError('invalid case ledger')
 chain=[ZERO];assets={};ids=set();previous=None
 for i,e in enumerate(d['events'],1):
  if not isinstance(e,dict) or set(e)!={'id','item','event','time','holder_from','holder_to','content_sha256'} or any(not tok(e[k]) for k in ('id','item','holder_to')) or e['id'] in ids or not sha(e['content_sha256']) or e['event'] not in ('collected','transferred','verified_copy') or (e['holder_from'] is not None and not tok(e['holder_from'])):raise ValueError('invalid or duplicate ledger event')
  t=e['time']
  if not isinstance(t,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',t):raise ValueError('expected UTC timestamp')
  dt=datetime.fromisoformat(t[:-1]+'+00:00')
  if previous is not None and dt<previous:raise ValueError('time went backward')
  previous=dt;ids.add(e['id']);k=e['item'];prior=assets.get(k)
  if e['event']=='collected':
   if prior is not None or e['holder_from'] is not None:raise ValueError('invalid initial collection')
  else:
   if prior is None or e['holder_from']!=prior[0] or not hmac.compare_digest(e['content_sha256'],prior[1]):raise ValueError('custody or content digest changed without recorded basis')
   if (e['event']=='verified_copy')!=(e['holder_from']==e['holder_to']):raise ValueError('event kind and custody change disagree')
  assets[k]=e['holder_to'],e['content_sha256']
  chain.append(hashlib.sha256(packed({'domain':'PreserveChain-v1','case':d['case'],'index':i,'prior':chain[-1],'event':e})).hexdigest())
 return chain
def reconcile(d,pin=None,extend=False):
 chain=prepare(d);count=len(chain)-1
 out={'case':d['case'],'count':count,'anchor_sha256':chain[-1],'matches_checkpoint':None}
 if pin is not None:
  if not isinstance(pin,dict) or set(pin)!={'case','count','anchor_sha256'} or not tok(pin['case']) or type(pin['count']) is not int or not 1<=pin['count']<=50000 or not sha(pin['anchor_sha256']):raise ValueError('invalid checkpoint')
  n=pin['count']
  out['matches_checkpoint']=(d['case']==pin['case'] and n<=count and (extend or n==count) and hmac.compare_digest(chain[n],pin['anchor_sha256']))
 return out
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def readfile(name):
 with open(name,'rb') as f:b=f.read(8388609)
 if len(b)>8388608:raise ValueError('maximum 8 MiB')
 return json.loads(b.decode(),object_pairs_hook=unique)
def main():
 p=argparse.ArgumentParser(description='PreserveChain | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('ledger');p.add_argument('--check');p.add_argument('--allow-extension',action='store_true');a=p.parse_args()
 try:
  if a.allow_extension and not a.check:raise ValueError('extension check needs a checkpoint')
  o=reconcile(readfile(a.ledger),readfile(a.check) if a.check else None,a.allow_extension)
  if not a.check:o.pop('matches_checkpoint')
  print(json.dumps(o,indent=2));return 1 if o.get('matches_checkpoint') is False else 0
 except (OSError,ValueError,RecursionError) as e:print('PreserveChain:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
