from grant_boundary import loads,reconcile
import copy
now='2026-12-13T11:15:00Z'
start='2026-12-12T00:00:00Z'
end='2026-12-14T00:00:00Z'
g={'id':'g','subject':'svc-etl','resource':'db/reporting','role':'read'}
a=dict(g,id='a',**{'from':start,'until':end})
f={'grants':[g],'approvals':[a]}
def status(grants,approvals):
 return reconcile(dict(grants=grants,approvals=approvals),now)['grants'][0]['status']
def fails(fn):
 try: fn()
 except (ValueError,TypeError): return
 raise AssertionError('accepted malformed input')
tests=[
 lambda: status([g],[a])=='covered',
 lambda: status([g],[])=='unapproved',
 lambda: status([dict(g,role='write')],[a])=='unapproved',
 lambda: status([g],[dict(a,until=now)])=='expired',
 lambda: status([g],[dict(a,**{'from':end,'until':'2026-12-15T00:00:00Z'})])=='not_yet_valid',
 lambda: status([g],[dict(a,until=now),dict(a,id='b',**{'from':end,'until':'2026-12-15T00:00:00Z'})])=='between_approvals',
 lambda: status([g],[a,dict(a,id='b')])=='overlapping_approvals',
 lambda: status([g],[dict(a,**{'from':now})])=='covered',
 lambda: fails(lambda:reconcile(f,'2026-12-13')) is None,
 lambda: fails(lambda:reconcile(dict(f,grants=[g,g]),now)) is None,
 lambda: fails(lambda:loads('{"grants":[],"grants":[]}')) is None,
 lambda: fails(lambda:reconcile(dict(f,approvals=[dict(a,until=start)]),now)) is None,
 lambda: reconcile(dict(f,grants=[dict(g,id='g'+str(i),resource='db/'+str(i)) for i in range(10000)]),now)['actionable']==10000,
]
for i,test in enumerate(tests,1): assert test(),i
