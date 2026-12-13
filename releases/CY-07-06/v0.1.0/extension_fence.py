# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@+-]{1,160}',s):raise ValueError('invalid ID or version')
 return s
def exact(d,s):
 if not isinstance(d,dict) or set(d)!=set(s.split()):raise ValueError('expected fields '+s)
def perms(xs):
 if not isinstance(xs,list) or len(xs)>1000:raise ValueError('invalid permission list')
 out=set()
 for x in xs:
  if not isinstance(x,str) or not 1<=len(x)<=300 or not x.isascii() or not all(c.isprintable() and not c.isspace() for c in x):raise ValueError('invalid permission')
  if x in out:raise ValueError('duplicate permission')
  out.add(x)
 return out
def audit(d):
 exact(d,'allowlist installed')
 if any(not isinstance(v,list) or len(v)>50000 for v in d.values()):raise ValueError('invalid list size')
 rules={};seen=set();out=[]
 for r in d['allowlist']:
  exact(r,'browser id version permissions')
  k=tuple(label(r[s]) for s in ('browser','id','version'))
  if k in rules:raise ValueError('duplicate approval')
  rules[k]=perms(r['permissions'])
 for r in d['installed']:
  exact(r,'device profile browser id version permissions enabled')
  k=tuple(label(r[s]) for s in ('browser','id','version'));v=perms(r['permissions']);enabled=r['enabled']
  host=tuple(label(r[s]) for s in ('device','profile'));u=host+k[:2]
  if u in seen or type(enabled) is not bool:raise ValueError('duplicate installation or invalid enabled flag')
  seen.add(u)
  missing=k not in rules
  extra=sorted(v-rules.get(k,set()))
  status='unapproved' if missing else ('permission_drift' if extra else 'approved')
  out.append(dict(device=host[0],profile=host[1],browser=k[0],id=k[1],version=k[2],enabled=enabled,status=status,unapproved_permissions=extra))
 out.sort(key=lambda r:(r['status']=='approved',not r['enabled'],r['device'],r['profile'],r['browser'],r['id']))
 return dict(installed=out,enabled_findings=sum(r['enabled'] and r['status']!='approved' for r in out),total_findings=sum(r['status']!='approved' for r in out))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Audit authorized offline browser extension snapshots');p.add_argument('source');p.add_argument('--fail-on-enabled-findings',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=audit(parse(raw))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_enabled_findings and o['enabled_findings']>0)
if __name__=='__main__':raise SystemExit(main())
