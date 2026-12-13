# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
TEMPLATES=('Deployment','StatefulSet','DaemonSet','Job','ReplicaSet')
def obj(x):
 if not isinstance(x,dict):raise ValueError('expected object')
 return x
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:-]{1,253}',s):raise ValueError('invalid resource name')
 return s
def context(x):return obj(x.get('securityContext',{}))
def boolean(x,k):
 v=x.get(k)
 if v is not None and type(v) is not bool:raise ValueError('invalid boolean '+k)
 return v
def audit(d):
 obj(d);items=d.get('items',[]) if d.get('kind')=='List' else [d]
 if not isinstance(items,list) or len(items)>10000:raise ValueError('invalid workload list')
 results=[];seen=set()
 for x in items:
  obj(x);kind=x.get('kind');m=obj(x.get('metadata'));key=(ident(kind),ident(m.get('namespace','default')),ident(m.get('name')))
  if key in seen:raise ValueError('duplicate workload')
  seen.add(key);s=obj(x.get('spec'))
  if kind in TEMPLATES:s=obj(obj(s.get('template')).get('spec'))
  elif kind=='CronJob':s=obj(obj(obj(obj(s.get('jobTemplate')).get('spec')).get('template')).get('spec'))
  elif kind!='Pod':raise ValueError('unsupported workload kind')
  pc=context(s);issues=[]
  for f in ('hostNetwork','hostPID','hostIPC'):
   if boolean(s,f):issues.append(dict(scope='pod',field=f,problem='must_be_false'))
  volumes=s.get('volumes',[])
  if not isinstance(volumes,list):raise ValueError('invalid volumes')
  for v in volumes:
   if 'hostPath' in obj(v):issues.append(dict(scope='pod',field='volumes',problem='hostPath_not_allowed'))
  unique=set()
  for lst in ('containers','initContainers','ephemeralContainers'):
   cs=s.get(lst,[])
   if not isinstance(cs,list) or (lst=='containers' and not cs) or len(cs)>1000:raise ValueError('invalid container list '+lst)
   for c in cs:
    obj(c);n=ident(c.get('name'));cx=context(c);scope=lst+'/'+n
    if n in unique:raise ValueError('duplicate container name')
    unique.add(n)
    checks=[]
    if boolean(cx,'privileged'):checks.append(('privileged','must_be_false'))
    if boolean(cx,'allowPrivilegeEscalation') is not False:checks.append(('allowPrivilegeEscalation','must_be_explicitly_false'))
    nonroot=boolean(cx,'runAsNonRoot')
    if (boolean(pc,'runAsNonRoot') if nonroot is None else nonroot) is not True:checks.append(('runAsNonRoot','must_be_true'))
    cap=obj(cx.get('capabilities',{}));drop=cap.get('drop',[])
    if not isinstance(drop,list) or any(not isinstance(z,str) for z in drop):raise ValueError('invalid dropped capabilities')
    if 'ALL' not in drop:checks.append(('capabilities.drop','must_include_ALL'))
    for f,v in checks:issues.append(dict(scope=scope,field=f,problem=v))
  results.append(dict(kind=key[0],namespace=key[1],name=key[2],issues=issues))
 results.sort(key=lambda r:(not r['issues'],r['namespace'],r['kind'],r['name']))
 return dict(workloads=results,workloads_with_issues=sum(bool(r['issues']) for r in results))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Check local Kubernetes workload manifests for selected container safeguards');p.add_argument('source');p.add_argument('--report-only',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:b=f.read(16000001)
  if len(b)>16000000:raise ValueError('input exceeds 16 MB')
  o=audit(parse(b))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not a.report_only and o['workloads_with_issues']>0)
if __name__=='__main__':raise SystemExit(main())
