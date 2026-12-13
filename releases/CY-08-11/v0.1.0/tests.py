from fix_fold import reconcile,parse
at='2026-12-13T12:45:00Z'
old='2026-12-10T00:00:00Z'
fresh='2026-12-13T12:00:00Z'
sla=dict(critical=1,high=2,medium=7,low=30,info=60)
f=dict(source='scanner-a',id='1',asset='service-x',location='module/a',rule='policy.example',severity='high',observed=old,state='open',owner='team-a')
b=dict(f,source='scanner-b',owner='team-b',severity='critical',observed=fresh)
def run(*r):return reconcile(dict(findings=list(r),sla_days=sla),at)
def fail(call):
 try:call()
 except ValueError:return True
 return False
cases=[
 lambda:run(f,b)['summary']==dict(open=1,closed=0,overdue=1,owner_conflicts=1),
 lambda:run(f,b)['queue'][0]['severity']=='critical',
 lambda:run(f,b)['queue'][0]['due']=='2026-12-11T00:00:00Z',
 lambda:run(f,b)==run(b,f),
 lambda:run(f,b)['queue'][0]['sources'][1]['source']=='scanner-b',
 lambda:run(dict(f,state='closed'),b)['queue'][0]['first_observed']==fresh,
 lambda:run(dict(f,state='closed'))['summary']['closed']==1,
 lambda:run(dict(f,owner=None))['queue'][0]['owner_missing'],
 lambda:run(f,dict(b,location='module/b'))['summary']['open']==2,
 lambda:run(dict(f,observed='2026-12-11T12:45:00Z'))['summary']['overdue']==0,
 lambda:fail(lambda:run(f,f)),
 lambda:fail(lambda:run(dict(f,observed='2026-12-14T00:00:00Z'))),
 lambda:fail(lambda:parse('{"findings":[],"findings":[]}')),
 lambda:run(*[dict(f,id=str(i),location='module/'+str(i)) for i in range(10000)])['summary']['open']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
