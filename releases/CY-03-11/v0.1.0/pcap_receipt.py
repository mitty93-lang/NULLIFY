# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,json,struct,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
MAGIC={b'\xd4\xc3\xb2\xa1':('<',1000000),b'\xa1\xb2\xc3\xd4':('>',1000000),b'\x4d\x3c\xb2\xa1':('<',1000000000),b'\xa1\xb2\x3c\x4d':('>',1000000000)}
def read_exact(f,n):
 b=f.read(n)
 if len(b)!=n:raise ValueError('truncated capture')
 return b
def summarize(f,width):
 if type(width) is not int or not 1<=width<=86400:raise ValueError('bucket seconds must be 1–86400')
 kind=read_exact(f,4)
 if kind not in MAGIC:raise ValueError('expected classic PCAP magic')
 endian,precision=MAGIC[kind];ma,mi,_,_,snap,link=struct.unpack(endian+'HHIIII',read_exact(f,20))
 if (ma,mi)!=(2,4) or not 1<=snap<=16*1024**2:raise ValueError('unsupported PCAP version or snap length')
 totals=collections.defaultdict(lambda:[0,0,0]);count=stored=original=clipped=reversals=0;previous=None;first=None;last=None
 for n in range(500001):
  payload=f.read(16)
  if not payload:break
  if len(payload)!=16 or n>=500000:raise ValueError('short header or packet count limit')
  sec,sub,inc,orig=struct.unpack(endian+'IIII',payload)
  if sub>=precision or inc>snap or inc>orig or stored+inc>256*1024**2:raise ValueError('invalid timestamp or packet size')
  remain=inc
  while remain:
   step=min(remain,65536);read_exact(f,step);remain-=step
  val=(sec,sub);first=val if first is None else min(first,val);last=val if last is None else max(last,val)
  if previous is not None and val<previous:reversals+=1
  previous=val;count+=1;stored+=inc;original+=orig;clipped+=int(inc<orig)
  row=totals[sec//width*width];row[0]+=1;row[1]+=inc;row[2]+=orig
 return dict(packet_count=count,captured_bytes=stored,original_bytes=original,truncated_packets=clipped,reversed_timestamp_steps=reversals,snap_length=snap,link_type_word=link,timestamp_units_per_second=precision,earliest=first,latest=last,buckets=[dict(start_unix_seconds=k,packets=v[0],captured_bytes=v[1],original_bytes=v[2]) for k,v in sorted(totals.items())])
def main():
 p=argparse.ArgumentParser(description='Summarize headers and lengths in a local classic PCAP')
 p.add_argument('source');p.add_argument('--bucket-seconds',type=int,default=60)
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':o=summarize(sys.stdin.buffer,a.bucket_seconds)
  else:
   with open(a.source,'rb') as f:o=summarize(f,a.bucket_seconds)
 except (ValueError,OSError,struct.error) as e:
  print('capture error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
