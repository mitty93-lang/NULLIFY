from response_queue import coordinate,parse
import copy
at='2026-12-13T11:45:00Z'
past='2026-12-13T11:00:00Z'
future='2026-12-13T12:00:00Z'
def task(k='A',owner='ops',priority=2,due=future,depends=None,done=None):
    return dict(id=k,owner=owner,title='Restore reporting',priority=priority,due=due,depends_on=depends or [],completed=done)
def outcome(*tasks):return coordinate(dict(incident='INC-42',tasks=list(tasks)),at)
example=[task('verify',done=past),task('restore',due=past,depends=['verify']),task('handoff',owner='lead',depends=['restore'])]
def fails(fn):
    try:fn()
    except ValueError:return True
    return False
tests=[
 lambda:outcome(*example)['ready'][0]['id']=='restore',
 lambda:outcome(*example)['waiting'][0]['waiting_on']==['restore'],
 lambda:outcome(*example)['owners']['ops']==dict(ready=1,waiting=0,done=1,overdue=1),
 lambda:outcome(task(due=at))['ready'][0]['overdue'] is False,
 lambda:outcome(task(due=past,done=at))['done'][0]['overdue'] is False,
 lambda:[x['id'] for x in outcome(task('A'),task('B',priority=1),task('C',priority=5,due=past))['ready']]==['C','B','A'],
 lambda:outcome(task('A',done=past),task('B',depends=['A'],done=past))['done'][0]['id']=='A',
 lambda:fails(lambda:outcome(task('A',depends=['B']),task('B',depends=['A']))),
 lambda:fails(lambda:outcome(task(depends=['missing']))),
 lambda:fails(lambda:outcome(task(),task())),
 lambda:fails(lambda:outcome(task(done=future))),
 lambda:fails(lambda:outcome(task('A'),task('B',depends=['A'],done=past))),
 lambda:fails(lambda:outcome(task('A',done=at),task('B',depends=['A'],done=past))),
 lambda:fails(lambda:parse('{"incident":"A","incident":"B"}')),
 lambda:len(outcome(*[task(str(i),depends=[str(i-1)] if i else []) for i in range(10000)])['waiting'])==9999,
]
for i,t in enumerate(tests,1):assert t(),i
