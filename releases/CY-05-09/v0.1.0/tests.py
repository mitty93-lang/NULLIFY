from case_relay import queue,parse
at='2026-12-13T16:56:39Z'
p=dict(category='report-a',owner='moderation',acknowledgement_minutes=30,escalation_minutes=60)
a=dict(id='case-1',category=p['category'],received='2026-12-13T15:56:39Z',state='new',assignee=None,acknowledged=None)
def run(xs=None,ps=None):return queue(dict(policy=[p] if ps is None else ps,cases=[a] if xs is None else xs),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['cases'][0]['state']=='needs_assignment',
 lambda:run()['escalations']==1,
 lambda:run([dict(a,received='2026-12-13T15:56:40Z')])['escalations']==0,
 lambda:run([dict(a,received='2026-12-13T16:26:39Z')])['cases'][0]['acknowledgment_late'] is False,
 lambda:run([dict(a,state='assigned',assignee='reviewer')])['cases'][0]['state']=='awaiting_ack',
 lambda:run([dict(a,state='assigned',assignee='reviewer',acknowledged=at)])['escalations']==0,
 lambda:run([dict(a,state='closed',assignee='reviewer',acknowledged=at)])['cases'][0]['acknowledgment_late'],
 lambda:run(ps=[])['cases'][0]['state']=='unrouted',
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:run([dict(a,state='assigned')])),
 lambda:f(lambda:run([dict(a,state='closed',assignee='reviewer')])),
 lambda:f(lambda:run([dict(a,acknowledged='2026-12-13T15:56:38Z')])),
 lambda:f(lambda:parse('{"cases":[],"cases":[]}')),
 lambda:run([dict(a,id='case-'+str(i)) for i in range(10000)])['escalations']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
