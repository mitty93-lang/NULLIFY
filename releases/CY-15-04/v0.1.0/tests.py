from trace_join import timeline,parse
import io,json
a=dict(tenant='tenant-a',trace='trace-a',source='identity',id='event1',action='sign-in',actor='user-opaque',when='2026-12-13T18:55:00Z',sequence=2)
b=dict(a,id='event2',when='2026-12-13T18:56:00Z',sequence=1)
def raw(items):return b''.join(json.dumps(r).encode()+b'\n' for r in items)
def run(*items):return timeline(io.BytesIO(raw(items)))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run(a,b)['traces'][0]['findings'][0]['event']=='event2',
 lambda:run(b,a)==run(a,b),
 lambda:run(a,a)['duplicates']==1,
 lambda:run(a,dict(a,tenant='other'))['unique_events']==2,
 lambda:len(run(a,dict(b,trace='other'))['traces'])==2,
 lambda:not run(a,dict(b,source='saas'))['traces'][0]['findings'],
 lambda:not run(a,dict(b,sequence=None))['traces'][0]['findings'],
 lambda:not run(a,dict(b,when=a['when'],sequence=2))['traces'][0]['findings'],
 lambda:run(a,dict(b,sequence=2))['traces'][0]['findings'][0]['flag']=='sequence_not_increasing',
 lambda:f(lambda:run(a,dict(a,sequence=0))),
 lambda:f(lambda:run(dict(a,sequence=True))),
 lambda:f(lambda:run(dict(a,when='2026-12-13'))),
 lambda:f(lambda:parse('{"id":"a","id":"b"}')),
 lambda:run(*[dict(a,id='id'+str(i),sequence=None) for i in range(10000)])['unique_events']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
