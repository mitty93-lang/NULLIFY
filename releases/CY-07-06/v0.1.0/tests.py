from extension_fence import audit,parse
a=dict(browser='managed-browser',id='sample.extension',version='1.0',permissions=['storage'])
b=dict(a,device='managed-1',profile='p-1',enabled=True)
def run(x=None,y=None):return audit(dict(allowlist=[a] if x is None else x,installed=[b] if y is None else y))
def rr(**kw):return run(y=[dict(b,**kw)])['installed'][0]
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:rr()['status']=='approved',
 lambda:rr(permissions=[])['status']=='approved',
 lambda:rr(permissions=['storage','tabs'])['unapproved_permissions']==['tabs'],
 lambda:rr(permissions=['tabs'])['status']=='permission_drift',
 lambda:rr(version='2.0')['status']=='unapproved',
 lambda:rr(browser='different')['status']=='unapproved',
 lambda:run(y=[dict(b,version='2.0',enabled=False)])['enabled_findings']==0,
 lambda:run(y=[dict(b,version='2.0',enabled=False)])['total_findings']==1,
 lambda:rr(permissions=['https://example.test/*'])['status']=='permission_drift',
 lambda:f(lambda:run(x=[a,a])),
 lambda:f(lambda:run(y=[b,b])),
 lambda:f(lambda:rr(enabled=1)),
 lambda:f(lambda:parse('{"installed":[],"installed":[]}')),
 lambda:run(y=[dict(b,device='host-'+str(i)) for i in range(10000)])['total_findings']==0,
]
for i,check in enumerate(cases,1):assert check(),i
