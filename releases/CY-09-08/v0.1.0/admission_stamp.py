# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def text(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',x):raise ValueError('invalid identifier')
 return x
def dig(x):
 if not isinstance(x,str) or not re.fullmatch('[a-fA-F0-9]{64}',x):raise ValueError('expected SHA-256 hex')
 return x.lower()
def stamp(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('invalid UTC timestamp')
 return dt.datetime.fromisoformat(x)
def fields(x,f):
 if not isinstance(x,dict) or set(x)!=set(f.split()):raise ValueError('expected fields '+f)
def decide(d,asof):
 at=stamp(asof);fields(d,'target candidate requirements evidence')
 target=text(d['target']);candidate=dig(d['candidate'])
 req=d['requirements'];ev=d['evidence']
 if not isinstance(req,list) or not 1<=len(req)<=1000 or not isinstance(ev,list) or len(ev)>100000:raise ValueError('invalid collection bounds')
 requirements={};seen=set();latest={}
 for x in req:
  fields(x,'check attestor max_age_minutes')
  key=text(x['check']);who=text(x['attestor']);age=x['max_age_minutes']
  if key in requirements or type(age) is not int or not 0<=age<=525600:raise ValueError('invalid or duplicate check policy')
  requirements[key]=(who,age)
 for x in ev:
  fields(x,'id check attestor artifact target when result')
  k=text(x['check']);rsa=dig(x['artifact']);env=text(x['target']);t=stamp(x['when']);o=x['result'];i=text(x['id']);w=text(x['attestor'])
  if i in seen or t>at or o not in ('pass','fail','pending'):raise ValueError('invalid or duplicate evidence')
  seen.add(i)
  if k not in requirements or rsa!=candidate or env!=target or w!=requirements[k][0]:continue
  prior=latest.get(k)
  if prior is None or t>prior[0]:latest[k]=(t,[(i,o)])
  elif t==prior[0]:prior[1].append((i,o))
 results=[]
 for k,(who,age) in sorted(requirements.items()):
  row=latest.get(k)
  if not row:status='missing'
  elif at-row[0]>dt.timedelta(minutes=age):status='stale'
  elif len({o for _,o in row[1]})!=1:status='conflicting'
  else:status={'pass':'ready','fail':'failed','pending':'pending'}[row[1][0][1]]
  results.append(dict(check=k,expected_attestor=who,status=status,receipt_ids=sorted(i for i,_ in row[1]) if row else []))
 return dict(as_of=asof,target=target,candidate=candidate,ready=all(x['status']=='ready' for x in results),checks=results)
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check release evidence against a local admission policy');p.add_argument('source');p.add_argument('--as-of',required=True)
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:b=f.read(16000001)
  if len(b)>16000000:raise ValueError('input exceeds 16 MB')
  out=decide(parse(b),a.as_of)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(not out['ready'])
if __name__=='__main__':raise SystemExit(main())
