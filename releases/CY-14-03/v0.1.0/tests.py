from share_envelope import prepare,parse
at='2026-12-13'
p=[dict(id='partner',fields=['title']),dict(id='internal',fields=['title','summary'])]
a=dict(id='advisory-1',expires=at,approved=True,audiences=['partner'],content=dict(title='Credential reset notice',summary='Private summary'))
def run(rs=None,who='partner',ps=None):return prepare(dict(audiences=p if ps is None else ps,advisories=[a] if rs is None else rs),who,at)
def fail(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:set(run()['package'])=={'audience','as_of','advisories'},
 lambda:run()['package']['advisories'][0]['content']=={'title':'Credential reset notice'},
 lambda:'Private summary' not in str(run()['package']),
 lambda:not run(who='internal')['package']['advisories'],
 lambda:run([dict(a,approved=False)])['validation']['omitted']['unapproved']==1,
 lambda:run([dict(a,expires='2026-12-12')])['validation']['omitted']['expired']==1,
 lambda:run([dict(a,content={'summary':'Private'})])['validation']['omitted']['nothing_shareable']==1,
 lambda:run([dict(a,audiences=['partner','internal'])],who='internal')['package']['advisories'][0]['content']==a['content'],
 lambda:fail(lambda:run(who='unknown')),
 lambda:fail(lambda:run([a,a])),
 lambda:fail(lambda:run([dict(a,audiences=['partner','partner'])])),
 lambda:fail(lambda:run([dict(a,content={'title':'embedded\nline'})])),
 lambda:fail(lambda:parse('{"audiences":[],"audiences":[]}')),
 lambda:run([dict(a,id='id-'+str(i)) for i in range(10000)])['validation']['kept']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
