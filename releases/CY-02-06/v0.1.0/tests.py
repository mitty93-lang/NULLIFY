from fleet_ready import readiness,version,parse
at='2026-12-13'
p=dict(platform='platform-a',minimum_version='12.2',encrypted=True,managed=True,freshness_days=3)
d=dict(id='mobile-1',owner='platform',platform=p['platform'])
s=dict(id=d['id'],observed=at,version='12.10',encrypted=True,managed=True)
def run(ds=None,ss=None,rr=None):
 return readiness(dict(rules=[p] if rr is None else rr,devices=[d] if ds is None else ds,snapshots=[s] if ss is None else ss),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['counts']['ready']==1,
 lambda:version('12.2')==version('12.2.0'),
 lambda:run(ss=[dict(s,version='12.1',encrypted=False,managed=False)])['devices'][0]['problems']==['version_below_minimum','encrypted_required','managed_required'],
 lambda:run(ss=[dict(s,observed='2026-12-10')])['counts']['ready']==1,
 lambda:run(ss=[dict(s,observed='2026-12-09')])['counts']['stale']==1,
 lambda:run(ss=[])['counts']['missing']==1,
 lambda:run(rr=[])['counts']['unmapped']==1,
 lambda:run(ss=[dict(s,id='extra')])['unknown_snapshot_ids']==['extra'],
 lambda:run(rr=[dict(p,encrypted=False,managed=False)],ss=[dict(s,encrypted=False,managed=False)])['counts']['ready']==1,
 lambda:f(lambda:run(ss=[dict(s,observed='2026-12-14')])),
 lambda:f(lambda:run(ss=[s,s])),
 lambda:f(lambda:version('12.2-beta')),
 lambda:f(lambda:parse('{"rules":[],"rules":[]}')),
 lambda:run(ds=[dict(d,id=str(i)) for i in range(10000)],ss=[dict(s,id=str(i)) for i in range(10000)])['counts']['ready']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
