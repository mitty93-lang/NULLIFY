from pulse_fence import monitor,parse
at='2026-12-13T12:26:39Z'
def ctrl(k='job'):return dict(id=k,owner='ops',cadence_seconds=60,grace_seconds=15)
def evt(when='2026-12-13T12:26:00Z',health='ok',k='job'):return dict(control=k,when=when,health=health)
def run(*events,controls=None):return monitor(dict(controls=[ctrl()] if controls is None else controls,events=list(events),future_tolerance_seconds=5),at)
def status(*events):return run(*events)['controls'][0]['status']
def err(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:status(evt())=='fresh',
 lambda:status()=='silent',
 lambda:status(evt('2026-12-13T12:25:23Z'))=='stale',
 lambda:status(evt('2026-12-13T12:25:24Z'))=='fresh',
 lambda:status(evt(health='degraded'))=='unhealthy',
 lambda:status(evt('2026-12-13T12:26:45Z'))=='future_clock',
 lambda:status(evt('2026-12-13T12:26:44Z'))=='fresh',
 lambda:run(evt(),evt())['duplicate_events']==1,
 lambda:run(evt(k='unexpected'))['unknown_control_ids']==['unexpected'],
 lambda:status(evt(health='failed'),evt('2026-12-13T12:26:20Z'))=='fresh',
 lambda:err(lambda:run(evt(),evt(health='failed'))),
 lambda:err(lambda:run(controls=[ctrl(),ctrl()])),
 lambda:err(lambda:parse('{"controls":[],"controls":[]}')),
 lambda:run(*[evt(k='job'+str(i)) for i in range(10000)],controls=[ctrl('job'+str(i)) for i in range(10000)])['counts']['fresh']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
