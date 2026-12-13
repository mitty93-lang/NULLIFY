from factor_bridge import assess,parse
at='2026-12-13'
m=dict(cohort='engineering',methods=['passkey','security-key'],minimum=1)
u=dict(id='user-1',cohort=m['cohort'],active=True,enrolled=['otp'])
v=dict(u,id='user-2',enrolled=['passkey'])
x=dict(person=u['id'],approved_by='secops',through=at)
def run(people=None,ex=None,policy=None):
 return assess(dict(policies=[m] if policy is None else policy,people=[u,v] if people is None else people,exceptions=[] if ex is None else ex),at)
def fails(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['counts']['covered']==1,
 lambda:run()['counts']['missing']==1,
 lambda:run()['people'][0]['id']==u['id'],
 lambda:run(ex=[x])['counts']['exception']==1,
 lambda:run(ex=[dict(x,through='2026-12-12')])['counts']['expired_exception']==1,
 lambda:run([dict(u,active=False)],ex=[x])['counts']['inactive']==1,
 lambda:run([dict(u,enrolled=['passkey'])],ex=[x])['counts']['covered']==1,
 lambda:run(policy=[dict(m,minimum=2)])['counts']['missing']==2,
 lambda:fails(lambda:run([u,u])),
 lambda:fails(lambda:run([dict(u,cohort='unknown')])),
 lambda:fails(lambda:run(ex=[dict(x,person='other')])),
 lambda:fails(lambda:run(policy=[dict(m,minimum=True)])),
 lambda:fails(lambda:parse('{"people":[],"people":[]}')),
 lambda:run([dict(v,id='a'+str(i)) for i in range(10000)])['counts']['covered']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
