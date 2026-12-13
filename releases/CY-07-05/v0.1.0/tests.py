from url_policy_check import evaluate
r=dict(host='example.test',mode='subtree',decision='block')
a=dict(id='q1',url='https://docs.example.test/private?token=inert-sample')
def run(rs=None,qs=None):return evaluate(dict(default='allow',rules=[r] if rs is None else rs,requests=[a] if qs is None else qs))
def decision(url):return run(qs=[dict(a,url=url)])['requests'][0]['decision']
def bad(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['held']==1,
 lambda:decision('https://example.test')=='block',
 lambda:decision('https://notexample.test')=='allow',
 lambda:decision('https://EXAMPLE.TEST.:443')=='block',
 lambda:decision('https://ai.other.test/')=='allow',
 lambda:decision('file:///tmp/file')=='invalid_url',
 lambda:decision('https://user:pass@example.test')=='invalid_url',
 lambda:decision('https://example.test:0')=='invalid_url',
 lambda:decision('https://127.0.0.1')=='invalid_url',
 lambda:run(rs=[r,dict(r,host='docs.example.test',mode='exact',decision='allow')])['held']==0,
 lambda:run(rs=[r,dict(r,host='docs.example.test',decision='allow')])['held']==0,
 lambda:'inert-sample' not in json.dumps(run()),
 lambda:bad(lambda:run(rs=[r,r])),
 lambda:run(qs=[dict(a,id='q'+str(i)) for i in range(10000)])['held']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
