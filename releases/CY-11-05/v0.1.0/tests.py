from file_seal import seal,unseal,read,newfile,CAP
import io
from cryptography.fernet import Fernet,InvalidToken
key=Fernet.generate_key()
def reject(f):
 try:f()
 except (ValueError,InvalidToken,OSError):return True
 return False
v=b'arbitrary\x00binary\xff'
token=seal(v,key)
cases=[
 lambda:unseal(token,key)==v,
 lambda:unseal(seal(b'',key),key)==b'',
 lambda:seal(v,key)!=token,
 lambda:reject(lambda:unseal(token,Fernet.generate_key())),
 lambda:reject(lambda:unseal(token[:-4],key)),
 lambda:reject(lambda:unseal(token+b'!!',key)),
 lambda:reject(lambda:unseal(token,b'not a key')),
 lambda:reject(lambda:seal(b'x'*(CAP+1),key)),
 lambda:reject(lambda:unseal(b'x'*(2*CAP+1),key)),
 lambda:read(io.BytesIO(b'xy'),2)==b'xy',
 lambda:reject(lambda:read(io.BytesIO(b'xyz'),2)),
 lambda:unseal(seal(b'a'*1048576,key),key)==b'a'*1048576,
 lambda:len(key)==44,
]
for i,check in enumerate(cases,1):assert check(),i
