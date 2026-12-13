from dataset_gate import examine
import io,json
a=dict(id='row-1',source='curator',split='train',group='study-a',content_sha256='a'*64,approved=True)
b=dict(a,id='row-2',split='test')
def raw(xs):return b''.join(json.dumps(x).encode()+b'\n' for x in xs)
def run(*xs):return examine(io.BytesIO(raw(xs)),['curator'])
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run(a)['ready'],
 lambda:not run()['ready'],
 lambda:run(a,a)['issue_counts']['duplicate_ids']==1,
 lambda:run(a,b)['issue_counts']['cross_split_contents']==1,
 lambda:run(a,b)['issue_counts']['cross_split_groups']==1,
 lambda:run(a,dict(b,group=None))['issue_counts']['cross_split_groups']==0,
 lambda:run(a,dict(b,content_sha256='A'*64))['issue_counts']['cross_split_contents']==1,
 lambda:run(a,dict(b,split='train'))['issue_counts']['cross_split_contents']==0,
 lambda:run(dict(a,approved=False))['issue_counts']['unapproved_rows']==1,
 lambda:run(dict(a,source='other'))['issue_counts']['outside_source_scope']==1,
 lambda:f(lambda:run(dict(a,content='unapproved field'))),
 lambda:f(lambda:run(dict(a,approved=1))),
 lambda:'study-a' not in json.dumps(run(a,b)),
 lambda:run(*[dict(a,id='r'+str(i)) for i in range(10000)])['split_counts']['train']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
