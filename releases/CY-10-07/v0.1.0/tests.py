from saas_census import inspect,parse
at='2026-12-13'
p=dict(id='standard',max_age_days=3,require_admin_mfa=True,disable_guest_links=True,require_audit_export=True)
t=dict(id='workspace-7',owner='apps',profile=p['id'])
s=dict(tenant=t['id'],observed=at,admin_mfa=True,guest_links=False,audit_export=True)
def run(ps=None,ts=None,ss=None):
 return inspect(dict(profiles=[p] if ps is None else ps,tenants=[t] if ts is None else ts,snapshots=[s] if ss is None else ss),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['counts']['ready']==1,
 lambda:run(ss=[dict(s,guest_links=True)])['tenants'][0]['policy_issues']==['disable_guest_links'],
 lambda:run(ss=[dict(s,admin_mfa=None)])['tenants'][0]['unknown_fields']==['admin_mfa'],
 lambda:run(ss=[])['counts']['missing']==1,
 lambda:run(ss=[dict(s,observed='2026-12-10')])['counts']['ready']==1,
 lambda:run(ss=[dict(s,observed='2026-12-09',admin_mfa=False)])['tenants'][0]['policy_issues']==[],
 lambda:run(ss=[dict(s,observed='2026-12-09')])['counts']['stale']==1,
 lambda:run(ss=[dict(s,tenant='rogue')])['unknown_tenant_snapshots']==['rogue'],
 lambda:run(ps=[dict(p,require_admin_mfa=False)],ss=[dict(s,admin_mfa=None)])['counts']['ready']==1,
 lambda:f(lambda:run(ss=[dict(s,observed='2026-12-14')])),
 lambda:f(lambda:run(ts=[dict(t,profile='missing')])),
 lambda:f(lambda:run(ss=[s,s])),
 lambda:f(lambda:parse('{"tenants":[],"tenants":[]}')),
 lambda:run(ts=[dict(t,id='a'+str(i)) for i in range(10000)],ss=[dict(s,tenant='a'+str(i)) for i in range(10000)])['counts']['ready']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
