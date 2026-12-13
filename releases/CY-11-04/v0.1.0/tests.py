from query_budget import inspect,parse
p=dict(actor='batch',resource='report-table',operation='read',max_actions=1,max_rows=100)
a=dict(id='evt1',when='2026-12-13T20:15:00Z',actor='batch',resource='report-table',operation='read',outcome='allowed',rows=100)
b=dict(a,id='evt2',rows=1)
def run(xs=None,rs=None):return inspect(dict(budgets=[p] if rs is None else rs,events=[a] if xs is None else xs))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['issue_counts']=={},
 lambda:run([a,b])['issue_counts']==dict(action_budget_exceeded=1,row_budget_exceeded=1),
 lambda:run([a,b])==run([b,a]),
 lambda:run([a,dict(b,when='2026-12-14T00:00:00Z')])['issue_counts']=={},
 lambda:run([dict(a,actor='new')])['issue_counts']==dict(no_budget=1),
 lambda:run([dict(a,operation='write')])['issue_counts']==dict(no_budget=1),
 lambda:run([dict(a,outcome='denied',rows=0)])['issue_counts']==dict(denied_activity=1),
 lambda:run([dict(a,outcome='denied',rows=0)])['daily_activity'][0]['allowed_actions']==0,
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:run([dict(a,rows=True)])),
 lambda:f(lambda:run([dict(a,outcome='denied')])),
 lambda:f(lambda:run(rs=[p,p])),
 lambda:f(lambda:parse('{"budgets":[],"budgets":[]}')),
 lambda:run([dict(a,id=str(i),rows=1) for i in range(10000)])['daily_activity'][0]['rows']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
