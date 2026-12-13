from risk_range import model,summarize
import random
e=dict(title='Illustrative supplier outage',frequency=[1,2,4],impact=[5000,20000,75000],control_frequency=[.3,.5,.7],control_impact=[.6,.8,1],threshold=50000,currency='USD')
m=model(e,2000,42)
def fail(x,n=100):
 try:model(x,n,42)
 except ValueError:return True
 return False
cases=[
 lambda:model(e,2000,42)==m,
 lambda:model(e,2000,43)!=m,
 lambda:m['baseline']['mean']>m['controlled']['mean']>0,
 lambda:m['baseline']['p95']>=m['baseline']['p90']>=m['baseline']['p50'],
 lambda:model(dict(e,frequency=[0,0,0]),100,2)['baseline']['mean']==0,
 lambda:model(dict(e,control_frequency=[0,0,0]),100,2)['controlled']['mean']==0,
 lambda:model(dict(e,control_frequency=[1,1,1],control_impact=[1,1,1]),100,2)['avoided']['mean']==0,
 lambda:fail(dict(e,frequency=[1,3,2])),
 lambda:fail(dict(e,impact=[1,2,float('inf')])),
 lambda:fail(dict(e,control_impact=[0,1,1.1])),
 lambda:fail(e,99),
 lambda:fail(dict(e,threshold=True)),
 lambda:summarize([0,1,2,3],1)['share_over_threshold']==.5,
 lambda:abs(model(dict(e,frequency=[3,3,3],impact=[10,10,10]),10000,5)['baseline']['mean']-30)<1,
]
for i,t in enumerate(cases,1):assert t(),i
