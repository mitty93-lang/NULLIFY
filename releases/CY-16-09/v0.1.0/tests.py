from board_pulse import calc,parse
d=dict(id='backup-exercise',owner='operations',direction='at_least',target_basis_points=9500)
m=dict(id=d['id'],period='dec',numerator=9,denominator=10)
p=dict(m,period='nov',numerator=8)
example=dict(current='dec',previous='nov',definitions=[d],measurements=[m,p])
def run(**xs):return calc(dict(example,**xs))
def row(**xs):return run(**xs)['metrics'][0]
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:row()['status']=='missed',
 lambda:row()['change_basis_points']==1000,
 lambda:row()['current_basis_points']==9000,
 lambda:row(definitions=[dict(d,direction='at_most')])['status']=='met',
 lambda:row(definitions=[dict(d,target_basis_points=9000)])['status']=='met',
 lambda:row(measurements=[p])['status']=='missing',
 lambda:row(measurements=[dict(m,numerator=0,denominator=0)])['status']=='zero_denominator',
 lambda:row(measurements=[m])['change_basis_points'] is None,
 lambda:row(measurements=[dict(m,numerator=1,denominator=3)])['current_basis_points']==3333.33,
 lambda:f(lambda:run(measurements=[dict(m,numerator=True)])),
 lambda:f(lambda:run(measurements=[m,m])),
 lambda:f(lambda:run(current='nov')),
 lambda:f(lambda:parse('{"current":"jan","current":"feb"}')),
 lambda:run(definitions=[dict(d,id='metric-'+str(i)) for i in range(5000)],measurements=[dict(m,id='metric-'+str(i)) for i in range(5000)])['counts']['missed']==5000,
]
for i,check in enumerate(cases,1):assert check(),i
