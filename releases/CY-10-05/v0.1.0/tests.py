from pod_preflight import audit,parse
c=dict(name='worker',securityContext=dict(allowPrivilegeEscalation=False,capabilities={'drop':['ALL']}))
s=dict(securityContext={'runAsNonRoot':True},containers=[c])
a=dict(kind='Pod',metadata=dict(name='workload'),spec=s)
def run(**changes):return audit(dict(a,spec=dict(s,**changes)))
def fields(o):return [r['field'] for r in o['workloads'][0]['issues']]
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:not fields(run()),
 lambda:fields(run(hostNetwork=True,hostPID=True))==['hostNetwork','hostPID'],
 lambda:fields(run(volumes=[{'hostPath':{}}]))==['volumes'],
 lambda:fields(run(containers=[dict(c,securityContext=dict(c['securityContext'],privileged=True))]))==['privileged'],
 lambda:fields(run(containers=[dict(c,securityContext={})]))==['allowPrivilegeEscalation','capabilities.drop'],
 lambda:fields(run(containers=[dict(c,securityContext=dict(c['securityContext'],runAsNonRoot=False))]))==['runAsNonRoot'],
 lambda:fields(run(initContainers=[dict(name='init')]))==['allowPrivilegeEscalation','capabilities.drop'],
 lambda:not fields(audit(dict(a,kind='Deployment',spec=dict(template=dict(spec=s))))),
 lambda:not fields(audit(dict(a,kind='CronJob',spec=dict(jobTemplate=dict(spec=dict(template=dict(spec=s))))))),
 lambda:f(lambda:run(hostPID='true')),
 lambda:f(lambda:run(containers=[c,c])),
 lambda:f(lambda:audit(dict(kind='List',items=[a,a]))),
 lambda:f(lambda:parse('{"kind":"Pod","kind":"List"}')),
 lambda:len(audit(dict(kind='List',items=[dict(a,metadata={'name':'x'+str(i)}) for i in range(5000)]))['workloads'])==5000,
]
for i,t in enumerate(cases,1):assert t(),i
