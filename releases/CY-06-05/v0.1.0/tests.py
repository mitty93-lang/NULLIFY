from guest_expiry import review,parse
at='2026-12-13'
p=dict(id='collab-a',max_guest_days=30,pending_days=7)
a=dict(workspace=p['id'],guest='external-x',sponsor='team-ops',state='active',invited='2026-11-11',activated='2026-11-12',expires='2026-12-12')
x=dict(workspaces=[p],memberships=[a])
def run(**kw):return review(dict(x,**kw),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
def issue(**kw):return run(memberships=[dict(a,**kw)])['memberships'][0]['issues']
cases=[
 lambda:issue()==['access_expired'],
 lambda:issue(activated='2026-11-13',expires=at)==[],
 lambda:issue(expires='2026-12-20')==['expiry_exceeds_policy','access_expired'],
 lambda:issue(sponsor=None)==['no_sponsor','access_expired'],
 lambda:issue(state='revoked')==[],
 lambda:issue(state='pending',activated=None,expires=None)==['stale_invitation'],
 lambda:issue(state='pending',activated=None,expires=None,invited='2026-12-06')==[],
 lambda:issue(activated=None,expires=None)==['activation_not_reported','expiry_not_reported'],
 lambda:run(workspaces=[])['memberships'][0]['issues']==['workspace_not_listed','access_expired'],
 lambda:f(lambda:run(memberships=[a,a])),
 lambda:f(lambda:issue(state='pending')),
 lambda:f(lambda:issue(expires='2026-11-01')),
 lambda:f(lambda:parse('{"memberships":[],"memberships":[]}')),
 lambda:run(memberships=[dict(a,guest=str(i)) for i in range(10000)])['needing_review']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
