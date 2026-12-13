from builder_witness import verify,parse
m=dict(id='source-lock',sha256='a'*64)
sub=dict(id='release.zip',sha256='b'*64)
p=dict(builder='official-build',source='repository',revision='commit-a',subjects=[sub],materials=[m],allow_extra_materials=False)
a=dict(id='run-1',builder=p['builder'],source=p['source'],revision=p['revision'],subject=sub['id'],sha256=sub['sha256'],materials=[m])
def run(r=None,pol=None):return verify(dict(policy=p if pol is None else pol,records=[a] if r is None else r))
def issue(x,pol=None):return run([x],pol)['records'][0]['issues']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:not issue(a),
 lambda:issue(dict(a,builder='another'))==['builder_mismatch'],
 lambda:issue(dict(a,source='other',revision='wrong'))==['source_mismatch','revision_mismatch'],
 lambda:issue(dict(a,sha256='c'*64))==['subject_digest_mismatch'],
 lambda:issue(dict(a,subject='other.zip'))==['unexpected_subject'],
 lambda:issue(dict(a,materials=[]))==['materials_missing'],
 lambda:issue(dict(a,materials=[dict(m,sha256='c'*64)]))==['material_digest_mismatch'],
 lambda:issue(dict(a,materials=[m,dict(m,id='extra')]))==['extra_materials'],
 lambda:not issue(dict(a,materials=[m,dict(m,id='extra')]),dict(p,allow_extra_materials=True)),
 lambda:run([])['subjects_without_matching_record']==['release.zip'],
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:run([dict(a,materials=[m,m])])),
 lambda:f(lambda:parse('{"records":[],"records":[]}')),
 lambda:run([dict(a,id='p'+str(i)) for i in range(6000)])['records_with_issues']==0,
]
for i,t in enumerate(cases,1):assert t(),i
