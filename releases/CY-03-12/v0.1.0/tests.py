from port_baseline import compare,parse,vlans,compact
a=dict(device='switch-01',port='port1',mode='trunk',vlans=['10-12',20],mtu=1500,admin_up=True)
b=dict(a,vlans=['10-11',20,21],mtu=9000)
def run(base=None,obs=None):return compare(dict(baseline=[a] if base is None else base,observed=[b] if obs is None else obs))
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['ports'][0]['issues']==['vlans','mtu'],
 lambda:run()['ports'][0]['vlans_missing']==['12'],
 lambda:run()['ports'][0]['vlans_added']==['21'],
 lambda:run(obs=[dict(a,vlans=[20,12,11,10,10])])['ports_with_drift']==0,
 lambda:run(base=[])['ports'][0]['issues']==['unexpected_port'],
 lambda:run(obs=[])['ports'][0]['issues']==['missing_port'],
 lambda:run(obs=[dict(a,admin_up=False)])['ports'][0]['issues']==['admin_up'],
 lambda:compact(vlans(['1-4094']))==['1-4094'],
 lambda:f(lambda:vlans(['4-2'])),
 lambda:f(lambda:vlans([4095])),
 lambda:f(lambda:run(obs=[dict(a,mode='routed')])),
 lambda:f(lambda:run(obs=[b,b])),
 lambda:f(lambda:parse('{"baseline":[],"baseline":[]}')),
 lambda:run(base=[dict(a,port='p'+str(i)) for i in range(10000)],obs=[dict(a,port='p'+str(i)) for i in range(10000)])['ports_with_drift']==0,
]
for i,t in enumerate(cases,1):assert t(),i
