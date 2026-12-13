from report_cluster import cluster,parse
at='2026-12-13T13:26:39Z'
a=dict(id='r1',fingerprint='a'*64,recipient='staff-7',when=at,state='pending')
b=dict(a,id='r2',when='2026-12-13T13:27:00Z',state='removed')
c=dict(a,id='r3',recipient='staff-9')
def run(*items):return cluster(dict(reports=list(items),window_minutes=60))['clusters']
def bad(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:len(run(a,b,c))==1,
 lambda:run(a,b,c)[0]['pending_recipients']==['staff-9'],
 lambda:run(a,b,c)[0]['recipients']==2,
 lambda:run(a,b,c)==run(c,b,a),
 lambda:len(run(a,dict(b,when='2026-12-13T14:26:39Z')))==1,
 lambda:len(run(a,dict(b,when='2026-12-13T14:26:40Z')))==2,
 lambda:len(run(a,dict(b,fingerprint='b'*64)))==2,
 lambda:len(run(a,dict(b,fingerprint='A'*64)))==1,
 lambda:run(a,dict(b,when=at))[0]['pending_recipients']==[],
 lambda:bad(lambda:run(a,a)),
 lambda:bad(lambda:run(dict(a,fingerprint='fake'))),
 lambda:bad(lambda:run(dict(a,when='13:00'))),
 lambda:bad(lambda:parse('{"reports":[],"reports":[]}')),
 lambda:run(*[dict(a,id='id'+str(i),recipient='u'+str(i)) for i in range(10000)])[0]['recipients']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
