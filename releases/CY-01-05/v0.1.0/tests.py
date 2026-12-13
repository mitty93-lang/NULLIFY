from seal_trail import inspect,parse
at='2026-12-13T23:15:00Z'
a=dict(asset='cabinet-a',owner='control-room',seal='registered-seal',max_age_hours=4)
b=dict(id='event-a',asset=a['asset'],when=at,seal=a['seal'],condition='intact')
x=dict(assets=[a],observations=[b])
def run(**kw):return inspect(dict(x,**kw),at)
def issue(**kw):return run(observations=[dict(b,**kw)])['assets'][0]['issues']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:not issue(),
 lambda:issue(seal='unexpected')==['seal_identifier_mismatch'],
 lambda:issue(condition='broken')==['seal_broken'],
 lambda:issue(condition='missing',seal=None)==['seal_missing'],
 lambda:issue(when='2026-12-13T19:15:00Z')==[],
 lambda:issue(when='2026-12-13T19:14:59Z')==['inspection_stale'],
 lambda:run(observations=[b,dict(b,id='b',seal='different')])['assets'][0]['issues']==['conflicting_latest_observations','seal_identifier_mismatch'],
 lambda:run(observations=[b,dict(b,id='b',when='2026-12-13T23:14:00Z',condition='broken')])['assets'][0]['concerning_observations_in_export']==1,
 lambda:run(observations=[])['assets'][0]['issues']==['no_observation'],
 lambda:run(assets=[])['unmatched_observations']==['event-a'],
 lambda:f(lambda:run(observations=[b,b])),
 lambda:f(lambda:issue(when='2026-12-13T23:15:01Z')),
 lambda:f(lambda:parse('{"assets":[],"assets":[]}')),
 lambda:len(run(assets=[dict(a,asset=str(i)) for i in range(10000)],observations=[])['assets'])==10000,
]
for i,t in enumerate(cases,1):assert t(),i
