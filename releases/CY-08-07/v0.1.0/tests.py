from review_route import audit,parse
a=dict(revision='rev1',author='dev-a',changes=['src/auth/main.py','src/app.py'],rules=[dict(prefix='src',team='code-review',approvals=1),dict(prefix='src/auth',team='security',approvals=2)],approvals=[dict(revision='rev1',team='code-review',reviewer='dev-b'),dict(revision='rev1',team='security',reviewer='dev-c')])
def run(**kw):return audit(dict(a,**kw))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:not run()['ready'],
 lambda:run()['teams'][0]['satisfied'],
 lambda:run()['teams'][1]['needed']==2 and run()['teams'][1]['matched_changes']==1,
 lambda:run(approvals=a['approvals']+[dict(a['approvals'][1],reviewer='dev-d')])['ready'],
 lambda:run(approvals=a['approvals']+[a['approvals'][1]])['teams'][1]['recorded']==1,
 lambda:run(approvals=a['approvals']+[dict(a['approvals'][1],reviewer='dev-a')])['ignored_approval_records']==1,
 lambda:run(approvals=a['approvals']+[dict(a['approvals'][1],revision='wrong')])['ignored_approval_records']==1,
 lambda:run(changes=['src-other/module.py'])['unmapped']==['src-other/module.py'],
 lambda:not run(changes=[])['ready'],
 lambda:f(lambda:run(changes=['src/../secret'])),
 lambda:f(lambda:run(changes=['src/x','src/x'])),
 lambda:f(lambda:run(rules=a['rules']+a['rules'])),
 lambda:f(lambda:parse('{"author":"a","author":"b"}')),
 lambda:run(changes=['src/'+str(i)+'.py' for i in range(10000)])['teams'][0]['matched_changes']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
