from release_sieve import assess,parse
at='2026-12-13'
r=dict(destination='partner-a',channel='share',max_classification='internal')
a=dict(id='transfer1',destination='partner-a',channel='share',classification='confidential')
e=dict(transfer=a['id'],destination=a['destination'],channel=a['channel'],classification=a['classification'],through=at,approved_by='owner-a')
def run(ts=None,rs=None,es=None):return assess(dict(routes=[r] if rs is None else rs,transfers=[a] if ts is None else ts,exceptions=[] if es is None else es),at)
def status(**kw):return run(**kw)['transfers'][0]['status']
def bad(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:status()=='blocked',
 lambda:status(ts=[dict(a,classification='internal')])=='allowed',
 lambda:status(es=[e])=='approved_exception',
 lambda:status(es=[dict(e,through='2026-12-12')])=='expired_exception',
 lambda:status(rs=[])=='unknown_route',
 lambda:run(es=[e])['hold']==0,
 lambda:status(ts=[dict(a,channel='different')])=='unknown_route',
 lambda:bad(lambda:run(es=[dict(e,classification='restricted')])),
 lambda:bad(lambda:run(es=[e],rs=[])),
 lambda:bad(lambda:run(ts=[a,a])),
 lambda:bad(lambda:run(rs=[r,r])),
 lambda:bad(lambda:run(ts=[dict(a,content='not accepted')])),
 lambda:bad(lambda:parse('{"routes":[],"routes":[]}')),
 lambda:run(ts=[dict(a,id=str(i)) for i in range(10000)])['hold']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
