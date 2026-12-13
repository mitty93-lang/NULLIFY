from model_roster import roster,parse
a=dict(model='ctrl-sorter',version='1.0',sha256='a'*64,owner='platform',state='approved',allowed_environments=['prod'])
b=dict(deployment='site-a',model=a['model'],version=a['version'],sha256=a['sha256'],environment='prod')
def run(r=None,d=None):return roster(dict(registry=[a] if r is None else r,deployments=[b] if d is None else d))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
def issues(r=None,d=None):return run(r,d)['deployments'][0]['issues']
cases=[
 lambda:run()['issues']==0,
 lambda:issues(d=[dict(b,sha256='A'*64)])==[],
 lambda:issues(d=[dict(b,sha256='b'*64)])==['hash_mismatch'],
 lambda:issues(d=[dict(b,version='2')])==['unregistered'],
 lambda:issues(d=[dict(b,environment='dev')])==['environment_not_allowed'],
 lambda:issues(r=[dict(a,owner=None)])==['owner_missing'],
 lambda:issues(r=[dict(a,state='retired')],d=[dict(b,sha256='b'*64,environment='dev')])==['retired_version','hash_mismatch','environment_not_allowed'],
 lambda:run(d=[])['approved_without_verified_deployment']==[dict(model=a['model'],version=a['version'])],
 lambda:run(d=[dict(b,sha256='b'*64)])['approved_without_verified_deployment']!=[],
 lambda:f(lambda:run(r=[a,a])),
 lambda:f(lambda:run(d=[b,b])),
 lambda:f(lambda:run(r=[dict(a,allowed_environments=['prod','prod'])])),
 lambda:f(lambda:parse('{"registry":[],"registry":[]}')),
 lambda:run(d=[dict(b,deployment='env-'+str(i)) for i in range(10000)])['issues']==0,
]
for i,t in enumerate(cases,1):assert t(),i
