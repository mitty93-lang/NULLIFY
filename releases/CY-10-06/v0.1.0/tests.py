from plan_anchor import evaluate,lookup,pointer,same,parse
import copy
resource={'address':'aws_db_instance.events','type':'aws_db_instance','mode':'managed','change':{'actions':['create'],'after':{'storage_encrypted':False,'backup_retention_period':14},'after_unknown':{}}}
plan={'format_version':'1.2','resource_changes':[resource]}
rules={'rules':[{'id':'encrypt','type':'aws_db_instance','path':'/storage_encrypted','op':'equals','value':True},{'id':'retention','type':'aws_db_instance','path':'/backup_retention_period','op':'minimum','value':7},{'id':'no-delete','type':'aws_db_instance','path':'','op':'deny_delete'}]}
def run(after=None,unknown=None,acts=None):
    r=copy.deepcopy(resource)
    if after is not None:r['change']['after']=after
    if unknown is not None:r['change']['after_unknown']=unknown
    if acts is not None:r['change']['actions']=acts
    return evaluate(dict(plan,resource_changes=[r]),rules)
def err(fn):
    try:fn()
    except (ValueError,TypeError):return True
    return False
tests=[
 lambda:run()['findings'][0]['status']=='failed' and len(run()['findings'])==1,
 lambda:not run({'storage_encrypted':True,'backup_retention_period':7})['findings'],
 lambda:run({'backup_retention_period':7})['findings'][0]['status']=='missing',
 lambda:run(unknown={'storage_encrypted':True})['findings'][0]['status']=='unknown',
 lambda:run(unknown=True)['findings'][0]['status']=='unknown' and len(run(unknown=True)['findings'])==2,
 lambda:run(acts=['delete'])['findings']==[{'address':'aws_db_instance.events','rule':'no-delete','status':'failed'}],
 lambda:len(run(acts=['create','delete'])['findings'])==2,
 lambda:run({'storage_encrypted':True,'backup_retention_period':True})['findings'][0]['rule']=='retention',
 lambda:not same(True,1) and not same({'x':True},{'x':1}),
 lambda:lookup({'p/':{'~name':[42]}},pointer('/p~1/~0name/0'))==42,
 lambda:err(lambda:pointer('/abc~3')),
 lambda:err(lambda:parse('1e10000')),
 lambda:err(lambda:parse('{"rules":[],"rules":[]}')),
 lambda:err(lambda:evaluate(dict(plan,resource_changes=[resource,resource]),rules)),
 lambda:evaluate(dict(plan,resource_changes=[]),rules)['unused_rules']==['encrypt','no-delete','retention'],
 lambda:evaluate(dict(plan,resource_changes=[dict(resource,address='id.'+str(i)) for i in range(10000)]),rules)['evaluations']==30000,
]
for i,test in enumerate(tests,1):assert test(),i
