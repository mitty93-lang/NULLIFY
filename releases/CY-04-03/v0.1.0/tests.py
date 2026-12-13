from role_separation import assess,parse
at='2026-12-13'
r=dict(id='duty',left_role='submit',right_role='approve')
a=dict(principal='user-x',scope='team-a',role='submit')
b=dict(a,role='approve')
e=dict(principal=a['principal'],scope=a['scope'],rule_id=r['id'],through=at,approved_by='risk-team')
def run(aa=None,rr=None,ee=None):return assess(dict(assignments=[a,b] if aa is None else aa,rules=[r] if rr is None else rr,exceptions=[] if ee is None else ee),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['holds']==1,
 lambda:run(ee=[e])['holds']==0,
 lambda:run(ee=[dict(e,through='2026-12-12')])['findings'][0]['status']=='expired_exception',
 lambda:run(aa=[a,dict(b,scope='team-b')])['holds']==0,
 lambda:run(aa=[a,dict(b,principal='user-y')])['holds']==0,
 lambda:run(aa=[a],ee=[e])['unneeded_exceptions'][0]['rule_id']=='duty',
 lambda:run(aa=[b,a])==run(),
 lambda:run(rr=[dict(r,left_role='approve',right_role='submit')])==run(),
 lambda:f(lambda:run(aa=[a,a])),
 lambda:f(lambda:run(rr=[r,dict(r,id='duplicate',left_role='approve',right_role='submit')])),
 lambda:f(lambda:run(ee=[dict(e,rule_id='unrecognized')])),
 lambda:f(lambda:run(ee=[e,e])),
 lambda:f(lambda:parse('{"rules":[],"rules":[]}')),
 lambda:run(aa=[dict(x,principal='person-'+str(i)) for i in range(10000) for x in (a,b)])['holds']==10000,
]
for i,case in enumerate(cases,1):assert case(),i
