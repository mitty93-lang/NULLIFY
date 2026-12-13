# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,hashlib,io,json,os,re,stat,sys,zipfile
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
CAP=32*1024**2
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('expected '+k)
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,119}',s):raise ValueError('invalid ID or filename')
 return s
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def read(path,limit):
 fd=os.open(path,os.O_RDONLY|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0))
 with os.fdopen(fd,'rb') as f:
  if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError('expected ordinary file')
  b=f.read(limit+1)
  if len(b)>limit:raise ValueError('input exceeds size limit')
  return b
def bind(m,candidates):
 fields(m,'bundle evidence');bundle=ident(m['bundle']);spec=m['evidence']
 if not isinstance(spec,list) or not 1<=len(spec)<=1000 or len(candidates)>1000:raise ValueError('invalid file count')
 files={};by={};casefold=set()
 for x in spec:
  fields(x,'name control sha256')
  name=ident(x['name']);control=ident(x['control']);h=x['sha256']
  if name.casefold() in casefold or not isinstance(h,str) or not re.fullmatch(r'[a-fA-F0-9]{64}',h):raise ValueError('invalid or duplicate manifest entry')
  casefold.add(name.casefold());by[name]=(control,h.lower())
 for path in candidates:
  name=ident(os.path.basename(path))
  if name in files:raise ValueError('duplicate candidate name')
  files[name]=path
 if files.keys()!=by.keys():raise ValueError('candidate names do not match the exact manifest set')
 buf=io.BytesIO();index={'bundle':bundle,'evidence':[]};size=0
 with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED) as z:
  def write(path,b):
   i=zipfile.ZipInfo(path,(2026,12,12,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b)
  for name in sorted(files):
   ctrl,h=by[name];b=read(files[name],CAP-size);size+=len(b)
   if hashlib.sha256(b).hexdigest()!=h:raise ValueError('checksum mismatch: '+name)
   write('evidence/'+name,b)
   index['evidence'].append(dict(name='evidence/'+name,control=ctrl,sha256=h,bytes=len(b)))
  write('index.json',(json.dumps(index,sort_keys=True,indent=2)+'\n').encode())
 return buf.getvalue()
def main():
 p=argparse.ArgumentParser(description='Create an offline, exact-byte audit evidence package')
 p.add_argument('manifest');p.add_argument('destination');p.add_argument('files',nargs='+')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  b=bind(parse(read(a.manifest,2000000)),a.files)
  fd=os.open(a.destination,os.O_CREAT|os.O_EXCL|os.O_WRONLY|getattr(os,'O_BINARY',0),0o600)
  with os.fdopen(fd,'wb') as f:f.write(b)
 except (OSError,ValueError,RecursionError) as e:
  print('bundle error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
