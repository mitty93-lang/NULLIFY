from firmware_ledger import check,parse
r=dict(model='sensor-a',version='2.0',sha256='a'*64,debug_enabled=False,secure_boot=True,rollback_protected=True)
a=dict(r,id='candidate-a')
def run(rs=None,ims=None):return check(dict(rules=[r] if rs is None else rs,images=[a] if ims is None else ims))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['needs_review']==0,
 lambda:run(ims=[dict(a,sha256='A'*64)])['needs_review']==0,
 lambda:run(ims=[dict(a,sha256='b'*64)])['images'][0]['mismatches']==['digest_mismatch'],
 lambda:run(ims=[dict(a,debug_enabled=True,secure_boot=False,rollback_protected=False)])['images'][0]['mismatches']==['debug_enabled','secure_boot','rollback_protected'],
 lambda:run(ims=[dict(a,rollback_protected=None)])['images'][0]['unreported']==['rollback_protected'],
 lambda:run(ims=[dict(a,version='3.0')])['images'][0]['mismatches']==['version_not_approved'],
 lambda:run(ims=[])['approved_without_match']==[dict(model=r['model'],version=r['version'])],
 lambda:run(ims=[a,dict(a,id='z',debug_enabled=True)])['images'][0]['id']=='z',
 lambda:f(lambda:run(rs=[r,r])),
 lambda:f(lambda:run(ims=[a,a])),
 lambda:f(lambda:run(ims=[dict(a,debug_enabled=0)])),
 lambda:f(lambda:run(ims=[dict(a,sha256='abc')])),
 lambda:f(lambda:parse('{"rules":[],"rules":[]}')),
 lambda:run(ims=[dict(a,id='a'+str(i)) for i in range(10000)])['needs_review']==0,
]
for i,t in enumerate(cases,1):assert t(),i
