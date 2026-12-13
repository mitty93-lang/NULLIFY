# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',s):raise ValueError('invalid opaque identifier')
 return s
def ts(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('timestamp must be UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(s)
def parse(raw):
 def pairs(rows):
  o={}
  for k,v in rows:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def timeline(stream):
 events={};seen={};duplicates=0;byte_count=0
 for i in range(300001):
  raw=stream.readline(8193)
  if not raw:break
  byte_count+=len(raw)
  if i>=300000 or len(raw)>8192 or byte_count>48*1024**2:raise ValueError('input limit exceeded')
  if not raw.strip():continue
  try:
   x=parse(raw);fields=('tenant','trace','source','id','action','actor','when','sequence')
   if not isinstance(x,dict) or set(x)!=set(fields):raise ValueError('invalid event fields')
   for k in fields[:6]:ident(x[k])
   t=ts(x['when']);seq=x['sequence']
   if seq is not None and (type(seq) is not int or not 0<=seq<=10**12):raise ValueError('invalid source sequence')
   k=(x['tenant'],x['source'],x['id'])
   if k in seen:
    if x!=seen[k]:raise ValueError('event ID conflict')
    duplicates+=1;continue
   seen[k]=x;events.setdefault((x['tenant'],x['trace']),[]).append((t,x))
  except ValueError as e:raise ValueError('line '+str(i+1)+': '+str(e)) from None
 result=[]
 for (tenant,trace),group in sorted(events.items()):
  group.sort(key=lambda p:(p[0],p[1]['source'],p[1]['id']))
  higher={};findings=[]
  from itertools import groupby
  for tm,same_time in groupby(group,key=lambda row:row[0]):
   batch={}
   for _,r in same_time:
    s=r['source'];v=r['sequence']
    if v is not None:
     if s in higher and v<=higher[s]:findings.append(dict(event=r['id'],source=s,flag='sequence_not_increasing'))
     batch[s]=max(v,batch.get(s,v))
   for s,v in batch.items():higher[s]=max(v,higher.get(s,v))
  result.append(dict(tenant=tenant,trace=trace,events=[p[1] for p in group],findings=findings))
 return dict(unique_events=len(seen),duplicates=duplicates,traces=result)
def main():
 p=argparse.ArgumentParser(description='Build a normalized cloud/identity timeline from offline JSONL')
 p.add_argument('source');p.add_argument('--fail-on-sequence',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':o=timeline(sys.stdin.buffer)
  else:
   with open(a.source,'rb') as f:o=timeline(f)
 except (ValueError,OSError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_sequence and any(t['findings'] for t in o['traces']))
if __name__=='__main__':raise SystemExit(main())
