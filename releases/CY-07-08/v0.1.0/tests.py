from cache_boundary import audit,parse
p=dict(id='account-area',cache_allowed=False,max_ttl=30,require_auth_bypass=True,require_cookie_bypass=True)
a=dict(id=p['id'],cache_enabled=True,ttl=40,auth_bypass=False,cookie_bypass=None)
def run(x=None,y=None):return audit(dict(expected=[p] if x is None else x,observed=[a] if y is None else y))
def issue(**kv):return run(y=[dict(a,**kv)])['routes'][0]['issues']
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:issue()==['cache_disallowed','ttl_above_policy','auth_bypass_disabled','cookie_bypass_unknown'],
 lambda:issue(cache_enabled=False)==[],
 lambda:issue(cache_enabled=None)==['unknown_cache_state'],
 lambda:'unknown_ttl' in issue(ttl=None),
 lambda:'ttl_above_policy' not in issue(ttl=30),
 lambda:'auth_bypass_unknown' in issue(auth_bypass=None),
 lambda:'cookie_bypass_unknown' not in issue(cookie_bypass=True),
 lambda:run(x=[])['routes'][0]['issues']==['unknown_route_class'],
 lambda:run(y=[])['routes'][0]['issues']==['missing_observed_route'],
 lambda:f(lambda:run(x=[p,p])),
 lambda:f(lambda:run(y=[a,a])),
 lambda:f(lambda:issue(ttl=True)),
 lambda:f(lambda:parse('{"expected":[],"expected":[]}')),
 lambda:run([dict(p,id='r'+str(i)) for i in range(10000)],[dict(a,id='r'+str(i),cache_enabled=False) for i in range(10000)])['routes_with_issues']==0,
]
for i,t in enumerate(cases,1):assert t(),i
