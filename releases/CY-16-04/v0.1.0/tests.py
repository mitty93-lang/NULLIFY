from vendor_span import classify,parse
def service(k,crit=True):return dict(id=k,owner='operations',critical=crit)
def link(k,v):return dict(consumer=k,supplier=v)
x=dict(services=[service('a'),service('b'),service('untracked',False)],suppliers=['c','d','e'],links=[link('a','c'),link('b','c'),link('a','d'),link('c','e'),link('d','e')],threshold=2)
def run(**y):return classify(dict(x,**y))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:next(r for r in run()['suppliers'] if r['supplier']=='e')['affected_services']==2,
 lambda:next(r for r in run()['suppliers'] if r['supplier']=='e')['direct_services']==0,
 lambda:next(r for r in run()['suppliers'] if r['supplier']=='e')['concentration'],
 lambda:next(r for r in run()['suppliers'] if r['supplier']=='c')['direct_services']==2,
 lambda:run()['critical_with_one_direct_supplier']==[dict(id='b',owner='operations',supplier='c')],
 lambda:run()['services_without_supplier_records']==[dict(id='untracked',owner='operations')],
 lambda:run(links=x['links'][::-1],suppliers=x['suppliers'][::-1],services=x['services'][::-1])==run(),
 lambda:f(lambda:run(links=x['links']+[link('e','c')])),
 lambda:f(lambda:run(links=x['links']+[link('a','missing')])),
 lambda:f(lambda:run(links=x['links']+x['links'])),
 lambda:f(lambda:run(services=x['services']+[service('c')])),
 lambda:f(lambda:run(threshold=True)),
 lambda:f(lambda:parse('{"services":[],"services":[]}')),
 lambda:run(services=[service('s'+str(i)) for i in range(10000)],links=[link('s'+str(i),'c') for i in range(10000)])['suppliers'][0]['affected_services']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
