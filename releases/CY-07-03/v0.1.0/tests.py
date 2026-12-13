from route_register import report,parse
a=dict(service='records',method='GET',path='/v1/item/{id}',exposure='private',owner='ops')
b=dict(a,exposure='public',owner=None)
def run(r=None,g=None):return report(dict(declared=[a] if r is None else r,gateway=[b] if g is None else g))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['routes'][0]['issues']==['exposure_broadened','owner_changed','observed_owner_missing'],
 lambda:run(g=[a])['routes_with_issues']==0,
 lambda:run(g=[])['issue_counts']=={'not_seen':1},
 lambda:run(r=[])['issue_counts']=={'undeclared':1,'observed_owner_missing':1},
 lambda:run(r=[dict(a,exposure='public')],g=[a])['issue_counts']=={'exposure_narrowed':1},
 lambda:run(g=[dict(a,method='POST')])['routes_with_issues']==2,
 lambda:run(g=[dict(a,path='/v1/item/{other}')])['routes_with_issues']==2,
 lambda:run(g=[dict(a,path='/')])['routes_with_issues']==2,
 lambda:f(lambda:run(g=[dict(a,path='/a/../b')])),
 lambda:f(lambda:run(g=[dict(a,path='/a?x=1')])),
 lambda:f(lambda:run(g=[a,a])),
 lambda:f(lambda:run(g=[dict(a,exposure='external')])),
 lambda:f(lambda:parse('{"gateway":[],"gateway":[]}')),
 lambda:run(g=[dict(a,path='/v1/item/'+str(i)) for i in range(10000)])['routes_with_issues']==10001,
]
for i,t in enumerate(cases,1):assert t(),i
