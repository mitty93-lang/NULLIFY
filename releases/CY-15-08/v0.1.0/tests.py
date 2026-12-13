from vault_lift import gate,parse
def approved(i,ds=None):return dict(id=i,sha256='a'*64,dependencies=ds or [])
def restored(i,sha='a'*64,v='passed'):return dict(id=i,sha256=sha,validation=v)
a=[approved('data'),approved('app',['data']),approved('edge',['app'])]
examples=[restored('data'),restored('app',v='pending'),restored('edge')]
def run(x=None,y=None):return gate(dict(approved=a if x is None else x,restored=examples if y is None else y))
def no(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['ready_in_dependency_order']==['data'],
 lambda:run()['hold']==[dict(id='app',issues=['validation_pending'],blocked_by=[]),dict(id='edge',issues=['blocked_dependency'],blocked_by=['app'])],
 lambda:run(y=[restored(k) for k in ('edge','app','data')])['ready_in_dependency_order']==['data','app','edge'],
 lambda:run(y=[restored('data',sha='A'*64)])['ready_in_dependency_order']==['data'],
 lambda:run(y=[restored('data',sha='b'*64)])['hold'][1]['issues']==['digest_mismatch'],
 lambda:run(y=[restored('data',v='failed')])['hold'][1]['issues']==['validation_failed'],
 lambda:run(y=[])['hold'][1]['issues']==['missing_restore'],
 lambda:run(y=examples+[restored('extra')])['unapproved_restores']==['extra'],
 lambda:run(x=a[::-1],y=examples[::-1])==run(),
 lambda:no(lambda:run(x=[approved('a',['b']),approved('b',['a'])])),
 lambda:no(lambda:run(x=[approved('a',['missing'])])),
 lambda:no(lambda:run(y=examples+examples)),
 lambda:no(lambda:parse('{"approved":[],"approved":[]}')),
 lambda:len(run([approved(str(i),[str(i-1)] if i else []) for i in range(10000)],[restored(str(i)) for i in range(10000)])['ready_in_dependency_order'])==10000,
]
for i,t in enumerate(cases,1):assert t(),i
