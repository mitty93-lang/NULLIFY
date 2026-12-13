# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
CONTROLS=('debug_enabled','secure_boot','rollback_protected')
def ident(v):
 if not isinstance(v,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,120}',v):raise ValueError('invalid model, version or image identifier')
 return v
def digest(v):
 if not isinstance(v,str) or not re.fullmatch('[a-fA-F0-9]{64}',v):raise ValueError('expected SHA-256 hex')
 return v.lower()
def exact(v,fields):
 if not isinstance(v,dict) or set(v)!=set(fields):raise ValueError('invalid record fields')
def check(d):
 exact(d,('rules','images'))
 if any(not isinstance(a,list) or len(a)>50000 for a in d.values()):raise ValueError('invalid list size')
 rules={};seen=set();matched=set();rows=[]
 for r in d['rules']:
  exact(r,('model','version','sha256',*CONTROLS))
  k=ident(r['model']),ident(r['version']);h=digest(r['sha256'])
  if k in rules or any(type(r[c]) is not bool for c in CONTROLS):raise ValueError('duplicate or invalid approved row')
  rules[k]=(h,r)
 for x in d['images']:
  exact(x,('id','model','version','sha256',*CONTROLS))
  i=ident(x['id']);k=ident(x['model']),ident(x['version']);h=digest(x['sha256'])
  if i in seen or any(x[c] is not None and type(x[c]) is not bool for c in CONTROLS):raise ValueError('duplicate image or invalid exported value')
  seen.add(i);r=rules.get(k);mismatches=[];unreported=[]
  if r is None:mismatches.append('version_not_approved')
  else:
   if h!=r[0]:mismatches.append('digest_mismatch')
   for c in CONTROLS:
    if x[c] is None:unreported.append(c)
    elif x[c]!=r[1][c]:mismatches.append(c)
   if not mismatches and not unreported:matched.add(k)
  rows.append(dict(id=i,model=k[0],version=k[1],mismatches=mismatches,unreported=unreported))
 rows.sort(key=lambda x:(not (x['mismatches'] or x['unreported']),x['model'],x['version'],x['id']))
 return dict(images=rows,needs_review=sum(bool(x['mismatches'] or x['unreported']) for x in rows),approved_without_match=[dict(model=m,version=v) for m,v in sorted(rules.keys()-matched)])
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check offline embedded firmware build inventory against approved metadata');p.add_argument('source');p.add_argument('--fail-on-issues',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=check(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_on_issues and bool(out['needs_review'] or out['approved_without_match']))
if __name__=='__main__':raise SystemExit(main())
