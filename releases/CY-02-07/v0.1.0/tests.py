from mobile_signal import triage,parse
at='2026-12-13T21:15:00Z'
d=dict(id='mobile-a',owner='devices')
a=dict(id='alert1',device=d['id'],episode='incident-x',kind='device_integrity',severity='high',state='open',observed='2026-12-13T21:00:00Z')
b=dict(a,id='alert2',observed=at,state='closed')
def run(xs=None,ds=None):return triage(dict(devices=[d] if ds is None else ds,alerts=[a] if xs is None else xs,expires_hours=2),at)
def bad(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['counts']['active']==1,
 lambda:run([a,b])['counts']['closed']==1,
 lambda:run([a,b])==run([b,a]),
 lambda:run([a,dict(b,id='a3',observed=a['observed'])])['counts']['conflicting']==1,
 lambda:run([a,dict(b,kind='untrusted_install')])['counts']['conflicting']==1,
 lambda:run([dict(a,observed='2026-12-13T19:15:00Z')])['counts']['active']==1,
 lambda:run([dict(a,observed='2026-12-13T19:14:59Z')])['counts']['stale']==1,
 lambda:run(ds=[])['unmatched_alert_ids']==['alert1'],
 lambda:run([a,dict(a,id='other',episode='different',severity='critical')])['episodes'][0]['episode']=='different',
 lambda:bad(lambda:run([a,a])),
 lambda:bad(lambda:run([dict(a,observed='2026-12-13T21:15:01Z')])),
 lambda:bad(lambda:run(ds=[d,d])),
 lambda:bad(lambda:parse('{"alerts":[],"alerts":[]}')),
 lambda:run([dict(a,id=str(i),episode=str(i)) for i in range(10000)])['counts']['active']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
