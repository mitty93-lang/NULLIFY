from key_cycle import review,parse
at='2026-12-13'
p=dict(id='signing',max_days=30,warning_days=7)
a=dict(vault='managed-vault',key='application-key',owner='platform',policy=p['id'],state='active',rotated='2026-11-10')
def run(rows=None,pol=None):return review(dict(policies=[p] if pol is None else pol,inventory=[a] if rows is None else rows),at)
def r(**changes):return run([dict(a,**changes)])['inventory'][0]
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:r()['status']=='overdue',
 lambda:r()['rotation_due']=='2026-12-10',
 lambda:r()['days_remaining']==-3,
 lambda:r(rotated='2026-11-13')['status']=='due_soon',
 lambda:r(rotated='2026-11-20')['status']=='due_soon',
 lambda:r(rotated='2026-11-21')['status']=='current',
 lambda:r(rotated=None)['status']=='missing_rotation',
 lambda:r(rotated=None,policy='unknown')['status']=='unmapped',
 lambda:r(state='retired')['status']=='retired',
 lambda:f(lambda:run([a,a])),
 lambda:f(lambda:run([dict(a,rotated='2026-12-14')])),
 lambda:f(lambda:run(pol=[dict(p,warning_days=31)])),
 lambda:f(lambda:parse('{"policies":[],"policies":[]}')),
 lambda:run([dict(a,key='k'+str(i)) for i in range(10000)])['counts']['overdue']==10000,
]
for i,check in enumerate(cases,1):assert check(),i
