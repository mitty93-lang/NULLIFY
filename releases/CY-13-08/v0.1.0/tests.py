from coverage_proof import prepare,parse
at='2026-12-13'
a=dict(asset='batch-1',control='immutable-retention',owner='backup',max_age_days=3)
b=dict(id='evidence-1',asset=a['asset'],control=a['control'],observed=at,result='pass',sha256='a'*64)
def run(req=None,receipts=None):
 return prepare(dict(requirements=[a] if req is None else req,receipts=[b] if receipts is None else receipts),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['counts']['covered']==1,
 lambda:run(receipts=[])['counts']['missing']==1,
 lambda:run(receipts=[dict(b,observed='2026-12-09')])['counts']['stale']==1,
 lambda:run(receipts=[dict(b,observed='2026-12-10')])['counts']['covered']==1,
 lambda:run(receipts=[dict(b,result='fail')])['counts']['failed']==1,
 lambda:run(receipts=[dict(b,result='not_run')])['counts']['not_run']==1,
 lambda:run(receipts=[b,dict(b,id='new',result='fail')])['counts']['conflicting']==1,
 lambda:run(receipts=[b,dict(b,id='new',sha256='b'*64)])['counts']['conflicting']==1,
 lambda:run(receipts=[b,dict(b,id='new',sha256='A'*64)])['counts']['covered']==1,
 lambda:run(receipts=[b,dict(b,id='new',result='fail',observed='2026-12-12')])['counts']['covered']==1,
 lambda:run(req=[])['unscoped_receipts']==['evidence-1'],
 lambda:f(lambda:run(receipts=[b,b])),
 lambda:f(lambda:parse('{"receipts":[],"receipts":[]}')),
 lambda:run(req=[dict(a,asset=str(i)) for i in range(10000)],receipts=[dict(b,id=str(i),asset=str(i)) for i in range(10000)])['counts']['covered']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
