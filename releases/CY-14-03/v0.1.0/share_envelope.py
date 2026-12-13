# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
FIELDS=('title','summary','recommended_action')
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@-]{1,100}',x):raise ValueError('invalid identifier')
 return x
def day(x):
 if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(x)
def exact(v,n):
 if not isinstance(v,dict) or set(v)!=set(n.split()):raise ValueError('expected '+n)
def prepare(doc,audience,asof):
 target=ident(audience);now=day(asof);exact(doc,'audiences advisories')
 if any(not isinstance(v,list) or len(v)>20000 for v in doc.values()):raise ValueError('invalid collection size')
 policy={}
 for r in doc['audiences']:
  exact(r,'id fields');k=ident(r['id']);f=r['fields']
  if not isinstance(f,list) or not f or any(x not in FIELDS for x in f) or len(set(f))!=len(f) or k in policy:raise ValueError('invalid or duplicate audience policy')
  policy[k]=set(f)
 if target not in policy:raise ValueError('unknown audience')
 out=[];ids=set(); omitted={x:0 for x in ('unapproved','wrong_audience','expired','nothing_shareable')}
 for x in doc['advisories']:
  exact(x,'id expires approved audiences content')
  k=ident(x['id']);exp=day(x['expires']);approve=x['approved'];allowed=x['audiences'];content=x['content']
  if k in ids or type(approve) is not bool or not isinstance(allowed,list) or len(allowed)>100 or not isinstance(content,dict) or not content.keys()<=set(FIELDS):raise ValueError('invalid or duplicate advisory')
  ids.add(k);names={ident(y) for y in allowed}
  if len(names)!=len(allowed) or not names<=policy.keys():raise ValueError('duplicate or unknown advisory audience')
  if any(not isinstance(v,str) or not 1<=len(v)<=2000 or any(not c.isprintable() for c in v) for v in content.values()):raise ValueError('invalid advisory text')
  if not approve:omitted['unapproved']+=1;continue
  if target not in names:omitted['wrong_audience']+=1;continue
  if exp<now:omitted['expired']+=1;continue
  selected={k:v for k,v in content.items() if k in policy[target]}
  if not selected:omitted['nothing_shareable']+=1;continue
  out.append(dict(id=k,expires=x['expires'],content=selected))
 out.sort(key=lambda r:r['id'])
 return dict(package=dict(audience=target,as_of=asof,advisories=out),validation=dict(kept=len(out),omitted=omitted))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Prepare local recipient-scoped advisory exports');p.add_argument('source');p.add_argument('--audience',required=True);p.add_argument('--as-of',required=True);p.add_argument('--validation-report',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=prepare(parse(raw),a.audience,a.as_of)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o['validation' if a.validation_report else 'package'],sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
