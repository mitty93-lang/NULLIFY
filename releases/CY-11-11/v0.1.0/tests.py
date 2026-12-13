from count_cloak import aggregate,parse
def r(i,c='common',g='recruiting'):return dict(subject='sub-'+str(i),cohort=g,category=c)
def run(*items,k=2):return aggregate(dict(k=k,records=list(items)))['cohorts']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
example=[r(1),r(2),r(3),r(4,'rare'),r(5,'balanced'),r(6,'balanced')]
cases=[
 lambda:not run(),
 lambda:not run(r(1)),
 lambda:run(r(1),r(2))=={'recruiting':dict(cells={'common':2},suppression_applied=False)},
 lambda:not run(r(1),r(2),r(3,'rare')),
 lambda:run(*example)=={'recruiting':dict(cells={'common':3},suppression_applied=True)},
 lambda:run(*example)==run(*example[::-1]),
 lambda:run(r(1),r(1),r(2))['recruiting']['cells']['common']==2,
 lambda:f(lambda:run(r(1),r(1,'other'))),
 lambda:'rare' not in str(run(*example)),
 lambda:run(r(1),r(2),r(3),r(4,'x'),r(5,'y'))['recruiting']['cells']=={'common':3},
 lambda:not run(*example,k=10),
 lambda:f(lambda:run(r(1),k=True)),
 lambda:f(lambda:parse('{"k":2,"k":3,"records":[]}')),
 lambda:run(*[r(i) for i in range(20000)])['recruiting']['cells']['common']==20000,
]
for i,t in enumerate(cases,1):assert t(),i
