from dependency_watch import inspect,parse
at='2026-12-13'
def c(k,ds=None):return dict(id=k,depends_on=ds or [],status='maintained',observed_release='2026-12-10',support_through='2027-12-10')
x=dict(roots=['app'],components=[c('app',['mid']),c('mid',['leaf']),dict(c('leaf'),status='archived')],thresholds=dict(release_age_days=90,support_warning_days=30))
def run(**kw):return inspect(dict(x,**kw),at)
def r(**kw):return run(components=[dict(c('app'),**kw)])['findings']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['findings'][0]['shortest_path']==['app','mid','leaf'],
 lambda:run()['findings'][0]['issues']==['archived'],
 lambda:not r(),
 lambda:r(status='unknown')[0]['issues']==['unknown_maintenance'],
 lambda:r(observed_release=None)[0]['issues']==['unknown_release_date'],
 lambda:r(support_through=None)[0]['issues']==['unknown_support_end'],
 lambda:r(support_through='2026-12-12')[0]['issues']==['support_ended'],
 lambda:r(support_through='2026-12-13')[0]['issues']==['support_ends_soon'],
 lambda:r(observed_release='2026-01-01')[0]['issues']==['release_age_exceeded'],
 lambda:run(components=[c('app',['mid']),c('mid',['app']),c('out')])['unreachable_components']==['out'],
 lambda:f(lambda:run(components=[c('app',['absent'])])),
 lambda:f(lambda:run(roots=['app','app'])),
 lambda:f(lambda:parse('{"roots":[],"roots":[]}')),
 lambda:len(run(components=[c('app')]+[c('d'+str(i)) for i in range(10000)])['unreachable_components'])==10000,
]
for i,check in enumerate(cases,1):assert check(),i
