from notice_ready import inspect,parse
at='2026-12-13T22:26:39Z'
past='2026-12-13T22:20:00Z'
early='2026-12-13T22:10:00Z'
a=dict(id='notice-1',audience='affected-cohort',owner='response',deadline=past,required_evidence=['fact-review'],evidence=[],approval=None,delivered_at=None)
ap=dict(by='incident-lead',when=early)
def run(items=None):return inspect(dict(incident='incident-example',tasks=[a] if items is None else items),at)
def r(**kw):return run([dict(a,**kw)])['notifications'][0]
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:r()['status']=='needs_evidence',
 lambda:r()['missing_evidence']==['fact-review'],
 lambda:r(evidence=['fact-review'])['status']=='needs_approval',
 lambda:r(evidence=['fact-review'],approval=ap)['status']=='ready',
 lambda:r(deadline=at)['deadline_missed'] is False,
 lambda:r(evidence=['fact-review'],approval=ap,delivered_at=past)['status']=='delivered',
 lambda:r(evidence=['fact-review'],approval=ap,delivered_at=at)['deadline_missed'],
 lambda:run()['overdue_undelivered']==1,
 lambda:f(lambda:r(delivered_at=past)),
 lambda:f(lambda:r(evidence=['fact-review'],approval=dict(ap,when=at),delivered_at=past)),
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:r(required_evidence=['same','same'])),
 lambda:f(lambda:parse('{"tasks":[],"tasks":[]}')),
 lambda:run([dict(a,id='task'+str(i)) for i in range(10000)])['overdue_undelivered']==10000,
]
for i,case in enumerate(cases,1):assert case(),i
