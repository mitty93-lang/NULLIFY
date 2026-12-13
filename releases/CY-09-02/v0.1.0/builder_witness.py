# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/+~-]{1,160}',s):raise ValueError('invalid ID')
 return s
def digest(s):
 if not isinstance(s,str) or not re.fullmatch(r'[0-9A-Fa-f]{64}',s):raise ValueError('expected SHA-256 hex')
 return s.lower()
def fields(v,n):
 if not isinstance(v,dict) or set(v)!=set(n.split()):raise ValueError('expected '+n)
def collection(x,maxn):
 if not isinstance(x,list) or len(x)>maxn:raise ValueError('invalid collection length')
 return x
def materials(r):
 o={}
 for v in collection(r,500):
  fields(v,'id sha256');k=ident(v['id'])
  if k in o:raise ValueError('duplicate material')
  o[k]=digest(v['sha256'])
 return o
def verify(doc):
 fields(doc,'policy records');p=doc['policy'];fields(p,'builder source revision subjects materials allow_extra_materials')
 builder,source,rev=map(ident,(p['builder'],p['source'],p['revision']))
 if type(p['allow_extra_materials']) is not bool:raise ValueError('allow_extra_materials must be boolean')
 sub=materials(p['subjects']);wanted=materials(p['materials'])
 if not sub:raise ValueError('at least one expected subject is required')
 seen=set();rows=[];ok=set()
 for x in collection(doc['records'],10000):
  fields(x,'id builder source revision subject sha256 materials');i=ident(x['id']);subject=ident(x['subject']);h=digest(x['sha256']);given=materials(x['materials'])
  if i in seen:raise ValueError('duplicate record ID')
  seen.add(i)
  issues=[]
  for f,v in [('builder',builder),('source',source),('revision',rev)]:
   if ident(x[f])!=v:issues.append(f+'_mismatch')
  if subject not in sub:issues.append('unexpected_subject')
  elif h!=sub[subject]:issues.append('subject_digest_mismatch')
  absent=sorted(wanted.keys()-given.keys());extra=sorted(given.keys()-wanted.keys());changed=sorted(k for k in wanted.keys()&given.keys() if wanted[k]!=given[k])
  if absent:issues.append('materials_missing')
  if changed:issues.append('material_digest_mismatch')
  if extra and not p['allow_extra_materials']:issues.append('extra_materials')
  if not issues:ok.add(subject)
  rows.append(dict(id=i,subject=subject,issues=issues,missing_materials=absent,changed_materials=changed,extra_materials=extra))
 rows.sort(key=lambda x:(not x['issues'],x['subject'],x['id']))
 return dict(records=rows,records_with_issues=sum(bool(x['issues']) for x in rows),subjects_without_matching_record=sorted(sub.keys()-ok))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check exported build provenance against declared release policy');p.add_argument('source');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  x=verify(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(x,sort_keys=True));return int(not a.report_only and bool(x['records_with_issues'] or x['subjects_without_matching_record']))
if __name__=='__main__':raise SystemExit(main())
