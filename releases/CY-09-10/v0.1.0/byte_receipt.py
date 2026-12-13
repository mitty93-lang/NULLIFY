# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,hashlib,json,os,re,stat,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
MAX=8*1024**3
def name(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,119}',s):raise ValueError('invalid artifact filename')
 return s
def parse(raw):
 def pairs(xs):
  result={}
  for k,v in xs:
   if k in result:raise ValueError('duplicate JSON key')
   result[k]=v
  return result
 return json.loads(raw,object_pairs_hook=pairs)
def manifest(m):
 if not isinstance(m,dict) or set(m)!={'release','files'}:raise ValueError('expected release and files')
 name(m['release']); files=m['files']
 if not isinstance(files,list) or not 1<=len(files)<=1000:raise ValueError('expected 1–1000 files')
 result={};total=0;casefold=set()
 for x in files:
  if not isinstance(x,dict) or set(x)!={'name','bytes','sha256'}:raise ValueError('invalid artifact record')
  k=name(x['name']);h=x['sha256'];n=x['bytes']
  if k.casefold() in casefold or type(n) is not int or not 0<=n<=MAX or not isinstance(h,str) or not re.fullmatch('[A-Fa-f0-9]{64}',h):raise ValueError('invalid or overlapping manifest entry')
  casefold.add(k.casefold());result[k]=(n,h.lower());total+=n
  if total>MAX:raise ValueError('expected total exceeds 8 GiB')
 return result
def measure(stream,n):
 h=hashlib.sha256();used=0
 while used<=n:
  chunk=stream.read(min(1048576,n-used+1))
  if not chunk:break
  used+=len(chunk);h.update(chunk)
 return used,h.hexdigest() if used==n else None
def verify(m,local):
 expected=manifest(m)
 if len(local)>1000:raise ValueError('too many candidate files')
 actual={}
 for path in local:
  n=name(os.path.basename(path))
  if n in actual:raise ValueError('duplicate local basename')
  actual[n]=path
 rows=[]
 for k in sorted(expected.keys()|actual.keys()):
  if k not in expected:rows.append(dict(name=k,status='unexpected'));continue
  if k not in actual:rows.append(dict(name=k,status='missing'));continue
  size,h=expected[k]
  flags=os.O_RDONLY| getattr(os,'O_NONBLOCK',0)
  try:
   fd=os.open(actual[k],flags)
   with os.fdopen(fd,'rb') as f:
    st=os.fstat(f.fileno())
    if not stat.S_ISREG(st.st_mode):rows.append(dict(name=k,status='not_regular'));continue
    if st.st_size!=size:rows.append(dict(name=k,status='wrong_size',actual_bytes=st.st_size));continue
    used,computed=measure(f,size)
    change=os.fstat(f.fileno())
    if st.st_size!=change.st_size or st.st_mtime_ns!=change.st_mtime_ns:rows.append(dict(name=k,status='changed_during_read'));continue
   s='wrong_size' if used!=size else ('verified' if computed==h else 'digest_mismatch')
   rows.append(dict(name=k,status=s,actual_bytes=used,actual_sha256=computed))
  except OSError:rows.append(dict(name=k,status='unreadable'))
 return dict(release=m['release'],files=rows,all_verified=all(x['status']=='verified' for x in rows))
def main():
 p=argparse.ArgumentParser(description='Verify downloaded release files against a trusted exact-byte manifest')
 p.add_argument('manifest');p.add_argument('files',nargs='*');a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.manifest=='-':raw=sys.stdin.buffer.read(2000001)
  else:
   with open(a.manifest,'rb') as f:raw=f.read(2000001)
  if len(raw)>2000000:raise ValueError('manifest exceeds 2 MB')
  o=verify(parse(raw),a.files)
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(not o['all_verified'])
if __name__=='__main__':raise SystemExit(main())
