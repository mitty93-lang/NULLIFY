from inference_window import inspect,parse
p=dict(model='model-a',min_samples=2,max_p95_ms=100,max_error_basis_points=5000)
a=dict(id='req-1',model=p['model'],when='2026-12-13T20:26:39Z',latency_ms=100,outcome='ok')
b=dict(a,id='req-2',latency_ms=101,outcome='timeout')
def run(rs=None,ps=None):return inspect(dict(window_minutes=30,requests=[a,b] if rs is None else rs,policies=[p] if ps is None else ps))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['windows'][0]['issues']==['latency_budget_exceeded'],
 lambda:run()['windows'][0]['p95_ms']==101,
 lambda:run()['windows'][0]['error_basis_points']==5000,
 lambda:run(ps=[dict(p,max_error_basis_points=4999)])['windows'][0]['issues']==['latency_budget_exceeded','error_budget_exceeded'],
 lambda:run([b])['windows'][0]['issues']==['insufficient_samples'],
 lambda:run(ps=[])['windows'][0]['issues']==['unknown_model_policy'],
 lambda:run([])['models_without_requests']==['model-a'],
 lambda:len(run([a,dict(b,when='2026-12-13T20:30:00Z')])['windows'])==2,
 lambda:run([b,a])==run(),
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:run([dict(a,latency_ms=True)])),
 lambda:f(lambda:run([dict(a,prompt='not in evidence schema')])),
 lambda:f(lambda:parse('{"requests":[],"requests":[]}')),
 lambda:run([dict(a,id=str(i)) for i in range(20000)])['windows'][0]['requests']==20000,
]
for i,check in enumerate(cases,1):assert check(),i
