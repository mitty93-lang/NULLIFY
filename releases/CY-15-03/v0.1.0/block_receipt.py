# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,hashlib,json,os,stat,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
MAX=8*1024**3
def inspect(a,b,step,max_runs):
 if type(step) is not int or not 4096<=step<=4194304 or step&(step-1):raise ValueError('block size must be a power of two from 4096 to 4194304')
 if type(max_runs) is not int or not 1<=max_runs<=10000:raise ValueError('invalid reported range limit')
 h=[hashlib.sha256(),hashlib.sha256()];sizes=[0,0];runs=[];changed=0;blocks=0;omitted=0;current=None
 def done(row):
  nonlocal omitted
  if row is None:return
  if len(runs)<max_runs:runs.append(row)
  else:omitted+=1
 while True:
  ca,cb=a.read(step),b.read(step)
  if not (ca or cb):break
  for i,v in enumerate((ca,cb)):
   h[i].update(v);sizes[i]+=len(v)
   if sizes[i]>MAX:raise ValueError('copy exceeds 8 GiB')
  if ca!=cb:
   changed+=1
   offset=blocks*step
   if current is None:current=dict(start=offset,end_exclusive=offset+max(len(ca),len(cb)))
   else:current['end_exclusive']=offset+max(len(ca),len(cb))
  else:done(current);current=None
  blocks+=1
 done(current)
 return dict(block_size=step,compared_blocks=blocks,changed_blocks=changed,changed_ranges=runs,omitted_ranges=omitted,left_bytes=sizes[0],right_bytes=sizes[1],left_sha256=h[0].hexdigest(),right_sha256=h[1].hexdigest(),equal=changed==0)
def open_copy(path):
 fd=os.open(path,os.O_RDONLY|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0))
 f=os.fdopen(fd,'rb')
 try:
  s=os.fstat(f.fileno())
  if not stat.S_ISREG(s.st_mode) or s.st_size>MAX:raise ValueError('expected regular copy up to 8 GiB')
  return f,s
 except BaseException:
  f.close();raise
def unchanged(f,s):
 t=os.fstat(f.fileno())
 return (s.st_size,s.st_ctime_ns,s.st_mtime_ns)==(t.st_size,t.st_ctime_ns,t.st_mtime_ns)
def main():
 p=argparse.ArgumentParser(description='Compare two explicitly selected forensic copies without dumping raw bytes')
 p.add_argument('left');p.add_argument('right');p.add_argument('--block-size',type=int,default=65536);p.add_argument('--max-ranges',type=int,default=1000);a=p.parse_args();print(C,file=sys.stderr)
 try:
  left,ls=open_copy(a.left)
  with left:
   right,rs=open_copy(a.right)
   with right:
    report=inspect(left,right,a.block_size,a.max_ranges)
    if not unchanged(left,ls) or not unchanged(right,rs):raise ValueError('input changed during comparison')
 except (ValueError,OSError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(report,sort_keys=True));return int(not report['equal'])
if __name__=='__main__':raise SystemExit(main())
