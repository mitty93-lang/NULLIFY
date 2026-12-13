# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
EPOCH=dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',s):raise ValueError('invalid source, outcome or event ID')
 return s
def stamp(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 x=dt.datetime.fromisoformat(s)
 if x<EPOCH:raise ValueError('timestamp before 1970')
 return int((x-EPOCH).total_seconds())
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def rollup(stream,minutes):
 if type(minutes) is not int or not 1<=minutes<=1440:raise ValueError('bucket size must be 1–1440 minutes')
 width=minutes*60;seen={};summary=collections.Counter();dups=0;bytes_read=0
 for line in range(500001):
  raw=stream.readline(8193)
  if not raw:break
  bytes_read+=len(raw)
  if line>=500000 or len(raw)>8192 or bytes_read>64*1024**2:raise ValueError('input limit exceeded')
  if not raw.strip():continue
  try:
   r=parse(raw)
   if not isinstance(r,dict) or set(r)!={'id','source','outcome','when'}:raise ValueError('invalid event fields')
   k=ident(r['source']),ident(r['id']);t=stamp(r['when']);v=ident(r['outcome'])
   if k in seen:
    if seen[k]!=(t,v):raise ValueError('conflicting duplicate event ID')
    dups+=1;continue
   seen[k]=(t,v);bucket=t//width*width;summary[bucket,k[0],v]+=1
  except ValueError as e:raise ValueError('line '+str(line+1)+': '+str(e)) from None
 return dict(bucket_minutes=minutes,unique_events=len(seen),duplicates=dups,buckets=[dict(start=(EPOCH+dt.timedelta(seconds=k[0])).isoformat().replace('+00:00','Z'),source=k[1],outcome=k[2],count=n) for k,n in sorted(summary.items())])
def main():
 p=argparse.ArgumentParser(description='Aggregate local JSONL security event exports into fixed UTC buckets');p.add_argument('source');p.add_argument('--minutes',type=int,default=60)
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':o=rollup(sys.stdin.buffer,a.minutes)
  else:
   with open(a.source,'rb') as f:o=rollup(f,a.minutes)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
