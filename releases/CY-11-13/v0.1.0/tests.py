from crypto_handoff import plan,parse
at='2026-12-13'
u='signature'
r=dict(use=u,algorithm='LEGACY-SIGN',replacement='NEW-SIGN',deadline='2027-01-01')
ok=dict(r,algorithm='NEW-SIGN',replacement=None,deadline=None)
a=dict(id='app-sign',owner='platform',use=u,algorithm='LEGACY-SIGN',supported=['NEW-SIGN'],criticality=1)
def run(assets=None,rules=None,date=at):
 return plan(dict(rules=[r,ok] if rules is None else rules,assets=[a] if assets is None else assets),date)
def fail(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['counts']['planned']==1,
 lambda:run([dict(a,supported=[])])['counts']['blocked']==1,
 lambda:run([dict(a,algorithm='NEW-SIGN')])['counts']['accepted']==1,
 lambda:run([dict(a,algorithm='UNKNOWN')])['counts']['unmapped']==1,
 lambda:run(date='2027-01-01')['counts']['planned']==1,
 lambda:run([dict(a,supported=[])],date='2027-01-02')['assets'][0]['replacement_supported'] is False,
 lambda:run(date='2027-01-02')['counts']['overdue']==1,
 lambda:fail(lambda:run(rules=[r])),
 lambda:fail(lambda:run(rules=[r,r,ok])),
 lambda:fail(lambda:run([a,a])),
 lambda:fail(lambda:run([dict(a,criticality=True)])),
 lambda:fail(lambda:parse('{"assets":[],"assets":[]}')),
 lambda:run([dict(a,algorithm='UNKNOWN',id='other'),a])['assets'][0]['id']=='other',
 lambda:run([dict(a,id='asset-'+str(i)) for i in range(10000)])['counts']['planned']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
