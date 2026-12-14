from block_receipt import inspect
import io,hashlib
a=b'A'*4096;b=b'B'*4096
def run(x,y,n=4096,cap=100):return inspect(io.BytesIO(x),io.BytesIO(y),n,cap)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run(a,a)['equal'],
 lambda:run(b'',b'')['compared_blocks']==0,
 lambda:run(a,b)['changed_blocks']==1,
 lambda:run(a+b,a+a)['changed_ranges']==[dict(start=4096,end_exclusive=8192)],
 lambda:run(a+b,b+a)['changed_ranges']==[dict(start=0,end_exclusive=8192)],
 lambda:run(a,a+b'X')['changed_ranges']==[dict(start=4096,end_exclusive=4097)],
 lambda:run(a+b+a,b+b+b,cap=1)['omitted_ranges']==1,
 lambda:run(a,b)['left_sha256']==hashlib.sha256(a).hexdigest(),
 lambda:run(a,a[:70])['right_bytes']==70,
 lambda:f(lambda:run(a,a,n=4097)),
 lambda:f(lambda:run(a,a,cap=0)),
 lambda:f(lambda:run(a,a,n=True)),
 lambda:run(a*1000,a*1000)['compared_blocks']==1000,
 lambda:not run(a,b)['equal'],
]
for i,t in enumerate(cases,1):assert t(),i
