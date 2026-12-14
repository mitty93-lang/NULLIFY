import argparse,json,sys,re
def audit(d):
 if not isinstance(d,dict) or set(d)!={'registry','requests'} or any(not isinstance(x,list) or len(x)>50000 for x in d.values()):raise ValueError('invalid export')
 def token(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9_-]{1,64}',s))
 def dom(s):return isinstance(s,str) and len(s)<=253 and '.' in s and all(re.fullmatch('[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',x) for x in s.lower().split('.'))
 known={};out={}
 for x in d['registry']:
  if not isinstance(x,dict) or set(x)!={'vendor','domains','destination'} or any(not token(x[k]) for k in ('vendor','destination')) or x['vendor'] in known or not isinstance(x['domains'],list) or not x['domains'] or any(not dom(y) for y in x['domains']):raise ValueError('invalid registry')
  known[x['vendor']]={y.lower() for y in x['domains']},x['destination']
 for x in d['requests']:
  if not isinstance(x,dict) or set(x)!={'request','vendor','sender','reply','destination'} or any(not token(x[k]) for k in ('request','vendor','destination')) or x['request'] in out or not dom(x['sender']) or not dom(x['reply']):raise ValueError('invalid or duplicate request')
  s,r=x['sender'].lower(),x['reply'].lower();v=known.get(x['vendor']); notes=[]
  if v is None:notes.append('unknown_vendor')
  else:
   if s not in v[0]:notes.append('unregistered_sender')
   if r not in v[0]:notes.append('unregistered_reply')
   if x['destination']!=v[1]:notes.append('destination_changed')
  if s!=r:notes.append('reply_differs')
  out[x['request']]=notes
 return {'requests':dict(sorted(out.items())), 'review_count':sum(bool(v) for v in out.values())}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='VendorCallback | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(audit(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('VendorCallback:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
