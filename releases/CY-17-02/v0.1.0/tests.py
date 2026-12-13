from counter_window import audit,parse
p=dict(id='sensor-a',max_gap_seconds=60,max_drop_basis_points=100,max_errors=1)
a=dict(monitor_id=p['id'],when='2026-12-13T23:25:39Z',received=100,dropped=10,errors=0)
b=dict(a,when='2026-12-13T23:26:39Z',received=199,dropped=11,errors=2)
x=dict(monitors=[p],samples=[a,b])
def run(**kw):return audit(dict(x,**kw))
def issue(**kw):return run(samples=[a,dict(b,**kw)])['intervals'][0]['issues']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:issue()==['error_budget_exceeded'],
 lambda:issue(dropped=12)==['drop_budget_exceeded','error_budget_exceeded'],
 lambda:issue(received=99)==['counter_reset'],
 lambda:issue(when='2026-12-13T23:26:40Z')==['sample_gap'],
 lambda:not issue(errors=1),
 lambda:run(samples=[b,a])==run(),
 lambda:run(samples=[a])['monitors_without_two_samples']==['sensor-a'],
 lambda:run(monitors=[])['unlisted_monitor_ids']==['sensor-a'],
 lambda:run(samples=[a,dict(b,received=100)])['intervals'][0]['received']==0,
 lambda:f(lambda:run(samples=[a,a])),
 lambda:f(lambda:issue(received=True)),
 lambda:f(lambda:issue(errors=2**64)),
 lambda:f(lambda:parse('{"samples":[],"samples":[]}')),
 lambda:len(run(monitors=[dict(p,id='m'+str(i)) for i in range(10000)],samples=[])['monitors_without_two_samples'])==10000,
]
for i,t in enumerate(cases,1):assert t(),i
