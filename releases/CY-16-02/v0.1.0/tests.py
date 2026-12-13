from policy_line import evaluate,parse
at='2026-12-13'
a=dict(id='p-1',owner='risk',next_review=at,controls=['active','retired','missing'])
c=[dict(id='active',state='active',owner=None),dict(id='retired',state='retired',owner='risk'),dict(id='extra',state='active',owner='risk')]
def run(p=None,cs=None):return evaluate(dict(policies=[a] if p is None else p,controls=c if cs is None else cs),at)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['issue_counts']==dict(unknown_controls=1,retired_controls=1,unowned_controls=1),
 lambda:run()['policies'][0]['unknown']==['missing'],
 lambda:run()['unassigned_active_controls']==['extra'],
 lambda:'review_overdue' in run([dict(a,next_review='2026-12-12')])['issue_counts'],
 lambda:'review_overdue' not in run()['issue_counts'],
 lambda:'no_control_links' in run([dict(a,controls=[])])['issue_counts'],
 lambda:'policy_owner_missing' in run([dict(a,owner=None)])['issue_counts'],
 lambda:not run([dict(a,controls=['extra'])],[c[-1]])['issue_counts'],
 lambda:run(cs=c[::-1])==run(),
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:run([dict(a,controls=['active','active'])])),
 lambda:f(lambda:parse('{"controls":[],"controls":[]}')),
 lambda:f(lambda:run([dict(a,next_review='2026-02-30')])),
 lambda:run([dict(a,id='x'+str(i)) for i in range(10000)])['issue_counts']['unknown_controls']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
