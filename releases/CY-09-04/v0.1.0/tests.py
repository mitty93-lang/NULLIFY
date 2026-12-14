from origin_pin import audit,name,parse
a=dict(project='Example_Package',version='1.0',registry='company',sha256='a'*64)
x=dict(pins=[a],resolved=[a])
def run(**kw):return audit(dict(x,**kw))
def issue(**kw):return run(resolved=[dict(a,**kw)])['projects'][0]['issues']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:not issue(),
 lambda:not issue(project='example.package'),
 lambda:name('A_-.B')=='a-b',
 lambda:not issue(sha256='A'*64),
 lambda:issue(registry='public')==['registry_changed'],
 lambda:issue(version='1.1',sha256='b'*64)==['version_changed','digest_changed'],
 lambda:run(pins=[])['projects'][0]['issues']==['unpinned_project'],
 lambda:run(resolved=[])['projects'][0]['issues']==['missing_resolution'],
 lambda:f(lambda:run(pins=[a,dict(a,project='example-package')])),
 lambda:f(lambda:issue(project='-bad')),
 lambda:f(lambda:issue(registry='https://example.test')),
 lambda:f(lambda:issue(sha256='abc')),
 lambda:f(lambda:parse('{"pins":[],"pins":[]}')),
 lambda:run(pins=[dict(a,project='p'+str(i)) for i in range(10000)],resolved=[])['projects_with_issues']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
