# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def name(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9._-]{0,118}[A-Za-z0-9])?',x):raise ValueError('invalid Python project name')
 return re.sub(r'[-_.]+','-',x).lower()
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_.+-]{1,120}',x):raise ValueError('invalid version or registry label')
 return x
def digest(x):
 if not isinstance(x,str) or not re.fullmatch('[a-fA-F0-9]{64}',x):raise ValueError('expected SHA-256 hex')
 return x.lower()
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected '+k)
def audit(d):
 fields(d,'pins resolved')
 if any(not isinstance(v,list) or len(v)>100000 for v in d.values()):raise ValueError('invalid list size')
 maps={}
 for k in ('pins','resolved'):
  out={}
  for r in d[k]:
   fields(r,'project version registry sha256')
   n=name(r['project']);v=label(r['version']);reg=label(r['registry']);h=digest(r['sha256'])
   if n in out:raise ValueError('duplicate normalized project in '+k)
   out[n]=(v,reg,h)
  maps[k]=out
 p,o=maps['pins'],maps['resolved'];rows=[]
 for n in sorted(p.keys()|o.keys()):
  a=p.get(n);b=o.get(n);issues=[]
  if a is None:issues.append('unpinned_project')
  elif b is None:issues.append('missing_resolution')
  else:
   issues=[x for i,x in enumerate(('version_changed','registry_changed','digest_changed')) if a[i]!=b[i]]
  rows.append(dict(project=n,issues=issues,pinned_version=a[0] if a else None,resolved_version=b[0] if b else None))
 rows.sort(key=lambda x:(not x['issues'],x['project']))
 return dict(projects=rows,projects_with_issues=sum(bool(x['issues']) for x in rows))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check a normalized offline Python package resolution export')
 p.add_argument('source');p.add_argument('--fail-on-drift',action='store_true');a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=audit(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_drift and o['projects_with_issues']>0)
if __name__=='__main__':raise SystemExit(main())
