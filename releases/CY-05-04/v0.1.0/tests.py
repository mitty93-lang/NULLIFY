from settlement_watch import reconcile,parse
a=dict(event='event-a',payment='payment-a',reference='auth-a',operation='authorize',currency='USD',minor=100)
b=dict(a,event='event-b',reference='cap-a',operation='capture')
c=dict(a,event='event-c',reference='refund-a',operation='refund',minor=40)
def run(*xs):return reconcile(dict(events=list(xs)))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:not run(a,b,c)['issue_counts'],
 lambda:run(a,a)['identical_event_replays']==1,
 lambda:run(a,b,dict(b,event='dup'))['payments'][0]['minor_totals']['capture']==100,
 lambda:run(a,b,dict(b,event='dup'))['issue_counts']=={'repeated_operation_reference':1},
 lambda:run(a,dict(b,minor=101))['issue_counts']=={'capture_over_authorization':1},
 lambda:run(a,b,dict(c,minor=101))['issue_counts']=={'refund_over_capture':1},
 lambda:run(a,dict(b,currency='EUR'))['payments'][0]['minor_totals'] is None,
 lambda:run(a,b,dict(b,event='dup',minor=5))['payments'][0]['minor_totals'] is None,
 lambda:run(a,b,c)==run(c,b,a),
 lambda:f(lambda:run(a,dict(a,minor=5))),
 lambda:f(lambda:run(dict(a,minor=True))),
 lambda:f(lambda:run(dict(a,number='should not appear'))),
 lambda:f(lambda:parse('{"events":[],"events":[]}')),
 lambda:len(run(*[dict(a,event='e'+str(i),payment='p'+str(i)) for i in range(10000)])['payments'])==10000,
]
for i,t in enumerate(cases,1):assert t(),i
