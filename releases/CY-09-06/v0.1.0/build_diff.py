# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,hashlib,json,stat,sys,zipfile
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
LIMIT=536870912
def digest(f,size=LIMIT):
 h=hashlib.sha256();n=0
 while True:
  b=f.read(1048576)
  if not b:break
  n+=len(b)
  if n>size:raise ValueError('archive exceeds resource limit')
  h.update(b)
 return h.hexdigest()
def inspect(f):
 whole=digest(f);f.seek(0)
 with zipfile.ZipFile(f) as z:
  infos=z.infolist()
  if len(infos)>50000 or sum(x.file_size for x in infos)>LIMIT:raise ValueError('archive exceeds resource limit')
  rows={};order=[]
  for info in infos:
   k=info.filename;order.append(k)
   if k in rows:raise ValueError('duplicate member')
   if not k or '\x00' in info.orig_filename or k.startswith('/') or '\\' in k or ':' in k or any(p in ('.','..','') for p in k.rstrip('/').split('/')):raise ValueError('unsafe member path')
   if info.flag_bits&1:raise ValueError('encrypted member')
   kind=stat.S_IFMT(info.external_attr>>16)
   if kind not in (0,stat.S_IFREG,stat.S_IFDIR):raise ValueError('unsupported member kind')
   if info.is_dir() and info.file_size:raise ValueError('directory with data')
   with z.open(info) as item:content=digest(item,info.file_size)
   rows[k]=(content,dict(time=info.date_time,mode=info.external_attr,compression=info.compress_type,flags=info.flag_bits,extra=info.extra.hex(),comment=info.comment.hex(),system=info.create_system))
  return whole,rows,order,z.comment.hex()
def compare(a,b):
 lh,l,lo,lc=inspect(a);rh,r,ro,rc=inspect(b)
 same=l.keys() & r.keys()
 changed=sorted(k for k in same if l[k][0]!=r[k][0])
 metadata={k:sorted(f for f in l[k][1] if l[k][1][f]!=r[k][1][f]) for k in sorted(same) if l[k][1]!=r[k][1]}
 left,right=sorted(l.keys()-r.keys()),sorted(r.keys()-l.keys())
 return dict(equal=lh==rh,left_sha256=lh,right_sha256=rh,left_only=left,right_only=right,content_changes=changed,metadata_changes=metadata,order_changed=lo!=ro,archive_comment_changed=lc!=rc)
def main():
 p=argparse.ArgumentParser(description='Compare independently built ZIPs without extraction');p.add_argument('first');p.add_argument('second')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  with open(a.first,'rb') as f,open(a.second,'rb') as g:result=compare(f,g)
 except (OSError,ValueError,RuntimeError,zipfile.BadZipFile,NotImplementedError,EOFError) as e:
  print('archive error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(result,sort_keys=True));return int(not result['equal'])
if __name__=='__main__':raise SystemExit(main())
