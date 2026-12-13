from event_buckets import rollup
import io,json
a=dict(id='evt-1',source='auth',outcome='allowed',when='2026-12-13T16:26:39Z')
b=dict(a,id='evt-2',when='2026-12-13T16:30:00Z',outcome='blocked')
def raw(rs):return b''.join(json.dumps(r).encode()+b'\n' for r in rs)
def run(*rs,m=30):return rollup(io.BytesIO(raw(rs)),m)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run(a,b)['unique_events']==2,
 lambda:run(a,b)['buckets'][0]['start']=='2026-12-13T16:00:00Z',
 lambda:run(a,b)['buckets'][1]['start']=='2026-12-13T16:30:00Z',
 lambda:run(a,a)['duplicates']==1,
 lambda:run(a,b)==run(b,a),
 lambda:run(a,dict(a,source='gateway'))['unique_events']==2,
 lambda:run(a,dict(a,id='evt-3'))['buckets'][0]['count']==2,
 lambda:run()['buckets']==[],
 lambda:f(lambda:run(a,dict(a,outcome='different'))),
 lambda:f(lambda:run(dict(a,when='1900-01-01T00:00:00Z'))),
 lambda:f(lambda:run(a,m=0)),
 lambda:f(lambda:rollup(io.BytesIO(b'x'*8193),30)),
 lambda:f(lambda:rollup(io.BytesIO(b'{"id":"a","id":"b"}'),30)),
 lambda:run(*[dict(a,id='i'+str(i)) for i in range(20000)])['buckets'][0]['count']==20000,
]
for i,t in enumerate(cases,1):assert t(),i
