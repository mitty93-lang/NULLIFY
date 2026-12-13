from byte_receipt import manifest,verify,parse,measure
import hashlib,io
b=b'fixture data'
f=dict(name='example-payload.txt',bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
m=dict(release='example-0.1.0',files=[f])
def bad(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:manifest(m)=={f['name']:(len(b),f['sha256'])},
 lambda:verify(m,[])['files'][0]['status']=='missing',
 lambda:verify(m,['/not/opened/extras.zip'])['files'][-1]['status']=='unexpected',
 lambda:verify(m,[f['name']])['files'][0]['status']=='unreadable',
 lambda:measure(io.BytesIO(b),len(b))==(len(b),f['sha256']),
 lambda:measure(io.BytesIO(b),len(b)-1)==(len(b),None),
 lambda:measure(io.BytesIO(b),len(b)+1)==(len(b),None),
 lambda:bad(lambda:manifest(dict(m,files=[f,dict(f,name=f['name'].upper())]))),
 lambda:bad(lambda:manifest(dict(m,files=[dict(f,name='../../f')]))),
 lambda:bad(lambda:manifest(dict(m,files=[dict(f,bytes=True)]))),
 lambda:bad(lambda:manifest(dict(m,files=[dict(f,sha256='abc')]))),
 lambda:bad(lambda:verify(m,['a/f.zip','b/f.zip'])),
 lambda:bad(lambda:parse('{"release":"a","release":"b","files":[]}')),
 lambda:len(manifest(dict(m,files=[dict(f,name=str(i)+'.zip') for i in range(1000)])))==1000,
]
for i,t in enumerate(cases,1):assert t(),i
