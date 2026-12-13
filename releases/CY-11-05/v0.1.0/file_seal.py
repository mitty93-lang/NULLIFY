# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,base64,binascii,os,re,stat,sys
from cryptography.fernet import Fernet,InvalidToken
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
CAP=16*1024**2
def read(f,cap):
 b=f.read(cap+1)
 if len(b)>cap:raise ValueError('input exceeds size limit')
 return b
def read_named(path,cap):
 flags=os.O_RDONLY|getattr(os,'O_BINARY',0)|getattr(os,'O_NONBLOCK',0)
 fd=os.open(path,flags)
 with os.fdopen(fd,'rb') as f:
  if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError('expected an ordinary input file')
  return read(f,cap)
def cipher(key):
 if not re.fullmatch(rb'[A-Za-z0-9_-]{43}=',key):raise ValueError('invalid key file format')
 if base64.urlsafe_b64encode(base64.urlsafe_b64decode(key))!=key:raise ValueError('invalid key encoding')
 return Fernet(key)
def seal(data,key):
 if len(data)>CAP:raise ValueError('plaintext exceeds 16 MiB')
 return cipher(key).encrypt(data)
def unseal(data,key):
 if len(data)>2*CAP:raise ValueError('ciphertext exceeds 32 MiB')
 if not re.fullmatch(rb'[A-Za-z0-9_-]+={0,2}',data) or len(data)%4:raise InvalidToken
 try:
  if base64.urlsafe_b64encode(base64.urlsafe_b64decode(data))!=data:raise InvalidToken
 except binascii.Error:raise InvalidToken from None
 b=cipher(key).decrypt(data)
 if len(b)>CAP:raise ValueError('plaintext exceeds 16 MiB')
 return b
def newfile(path,data):
 # Do not replace an existing file or follow an existing destination symlink.
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|getattr(os,'O_BINARY',0),0o600)
 try:
  with os.fdopen(fd,'wb') as f:
   f.write(data);f.flush();os.fsync(f.fileno())
 except OSError:
  raise OSError('output write did not complete; remove partial output before retrying') from None
def main():
 p=argparse.ArgumentParser(description='Encrypt or decrypt a local file using authenticated Fernet tokens');sub=p.add_subparsers(dest='op',required=True)
 k=sub.add_parser('keygen');k.add_argument('key')
 for op in ('seal','unseal'):
  s=sub.add_parser(op);s.add_argument('key');s.add_argument('source');s.add_argument('destination')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.op=='keygen':newfile(a.key,Fernet.generate_key()+b'\n');return 0
  key=read_named(a.key,64).rstrip(b'\r\n')
  data=read_named(a.source,CAP if a.op=='seal' else 2*CAP)
  out=(seal if a.op=='seal' else unseal)(data,key)
  newfile(a.destination,out)
 except InvalidToken:
  print('error: ciphertext failed authentication; no output created',file=sys.stderr);return 1
 except (OSError,ValueError) as e:
  print('error: '+str(e),file=sys.stderr);return 2
 return 0
if __name__=='__main__':raise SystemExit(main())
