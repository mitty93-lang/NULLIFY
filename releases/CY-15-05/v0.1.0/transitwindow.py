import argparse,json,re,sys
from datetime import datetime
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
def compare(d):
 if not isinstance(d,dict) or set(d)!={'tolerance_seconds','mail','network'}:raise ValueError('expected tolerance_seconds, mail and network')
 tol=d['tolerance_seconds']
 if type(tol) is not int or not 0<=tol<=1800 or any(not isinstance(d[k],list) or len(d[k])>50000 for k in ('mail','network')):raise ValueError('invalid tolerance or export size')
 def opaque(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,80}',s))
 def timestamp(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)',s):raise ValueError('explicit timezone and seconds required')
  return int(datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())
 def index(name):
  rows=[];seen=set()
  for x in d[name]:
   if not isinstance(x,dict) or set(x)!={'record','trace','time','evidence_sha256'} or not opaque(x['record']) or not opaque(x['trace']) or not isinstance(x['evidence_sha256'],str) or not re.fullmatch('[a-f0-9]{64}',x['evidence_sha256']) or x['record'] in seen:raise ValueError('invalid or duplicate evidence row')
   seen.add(x['record']);rows.append((timestamp(x['time']),x['record'],x['trace'],x['evidence_sha256']))
  return rows
 m=index('mail');n=index('network');groups=defaultdict(list)
 for ts,record,trace,sha in n:groups[trace].append((ts,record,sha))
 for a in groups.values():a.sort()
 times={k:[x[0] for x in a] for k,a in groups.items()}
 rows=[];coverage={k:[0]*(len(a)+1) for k,a in groups.items()}
 for ts,record,trace,sha in sorted(m,key=lambda x:x[1]):
  ix=times.get(trace,[]);lo=bisect_left(ix,ts-tol);hi=bisect_right(ix,ts+tol);size=hi-lo
  candidate=groups[trace][lo] if size==1 else None
  if size:coverage[trace][lo]+=1;coverage[trace][hi]-=1
  rows.append((ts,record,sha,size,candidate,trace,lo))
 for arr in coverage.values():
  for i in range(1,len(arr)):arr[i]+=arr[i-1]
 out=[]
 for ts,record,sha,size,c,trace,lo in rows:
  k='unmatched' if size==0 else ('multiple_candidates' if size>1 else ('network_record_reused' if coverage[trace][lo]>1 else 'unique_candidate'))
  out.append({'mail_record':record,'mail_evidence_sha256':sha,'status':k,'candidate_count':size,'network_record':c[1] if k=='unique_candidate' else None,'network_evidence_sha256':c[2] if k=='unique_candidate' else None,'offset_seconds':c[0]-ts if k=='unique_candidate' else None})
 return {'mail_review':out,'counts':dict(sorted(Counter(x['status'] for x in out).items()))}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='TransitWindow | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(compare(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,OverflowError,RecursionError) as e:print('TransitWindow:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
