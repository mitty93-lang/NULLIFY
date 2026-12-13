from admission_stamp import decide,parse
at='2026-12-13T22:45:00Z'
p=dict(check='tests',attestor='approved-runner',max_age_minutes=60)
a=dict(id='r1',check='tests',attestor='approved-runner',artifact='a'*64,target='staging',when=at,result='pass')
x=dict(target='staging',candidate='a'*64,requirements=[p],evidence=[a])
def run(**kw):return decide(dict(x,**kw),at)
def r(**kw):return run(evidence=[dict(a,**kw)])['checks'][0]['status']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['ready'],
 lambda:r(artifact='A'*64)=='ready',
 lambda:r(artifact='b'*64)=='missing',
 lambda:r(target='other')=='missing',
 lambda:r(attestor='wrong')=='missing',
 lambda:r(result='fail')=='failed',
 lambda:r(result='pending')=='pending',
 lambda:r(when='2026-12-13T21:45:00Z')=='ready',
 lambda:r(when='2026-12-13T21:44:59Z')=='stale',
 lambda:run(evidence=[a,dict(a,id='r2',result='fail')])['checks'][0]['status']=='conflicting',
 lambda:f(lambda:run(evidence=[a,a])),
 lambda:f(lambda:run(requirements=[])),
 lambda:f(lambda:parse('{"target":"a","target":"b"}')),
 lambda:len(run(evidence=[dict(a,id=str(i)) for i in range(10000)])['checks'][0]['receipt_ids'])==10000,
]
for i,t in enumerate(cases,1):assert t(),i
