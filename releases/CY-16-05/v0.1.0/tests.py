from vendor_grade import grade,parse
at='2026-12-13'
a=dict(id='access',weight=3,max_age_days=10,required=True)
b=dict(a,id='recovery',weight=1,required=False)
v=dict(id='vendor-a',owner='procurement')
e=dict(vendor=v['id'],criterion=a['id'],observed=at,score=100)
f=dict(e,criterion=b['id'],score=60)
x=dict(criteria=[a,b],vendors=[v],evidence=[e,f])
def run(**kw):return grade(dict(x,**kw),at)
def r(**kw):return run(**kw)['vendors'][0]
def bad(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:r()['score']==90,
 lambda:r()['coverage_pct']==100 and r()['complete'],
 lambda:r(evidence=[e])['coverage_pct']==75 and r(evidence=[e])['score']==100,
 lambda:r(evidence=[f])['required_gaps']==['access'],
 lambda:r(evidence=[])['score'] is None,
 lambda:r(evidence=[dict(e,observed='2026-12-02'),f])['stale']==['access'],
 lambda:r(evidence=[dict(e,observed='2026-12-03'),f])['complete'],
 lambda:run(evidence=[f])['vendors_missing_required_evidence']==1,
 lambda:r(evidence=[e])['required_gaps']==[],
 lambda:bad(lambda:run(evidence=[e,e])),
 lambda:bad(lambda:run(evidence=[dict(e,score=True)])),
 lambda:bad(lambda:run(evidence=[dict(e,criterion='missing')])),
 lambda:bad(lambda:parse('{"criteria":[],"criteria":[]}')),
 lambda:len(run(vendors=[dict(v,id='v'+str(i)) for i in range(10000)],evidence=[])['vendors'])==10000,
]
for i,check in enumerate(cases,1):assert check(),i
