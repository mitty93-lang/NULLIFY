# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,json,math,re,sys
CREDIT='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
MISSING=object()
def pointer(s):
    if not isinstance(s,str) or len(s)>256 or not s.startswith('/') or re.search(r'~(?![01])',s): raise ValueError('invalid JSON pointer')
    return [x.replace('~1','/').replace('~0','~') for x in s[1:].split('/')]
def lookup(x,parts):
    for p in parts:
        if isinstance(x,dict) and p in x:x=x[p]
        elif isinstance(x,list) and re.fullmatch(r'0|[1-9][0-9]{0,8}',p) and int(p)<len(x):x=x[int(p)]
        else:return MISSING
    return x
def unknown(x,parts):
    for p in parts:
        if x is True:return True
        x=lookup(x,[p])
    return x is True
def same(a,b):
    if type(a) is not type(b):return False
    if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
    return a==b
def evaluate(plan,pol):
    fp=plan.get('format_version') if isinstance(plan,dict) else None
    if not isinstance(fp,str) or not re.fullmatch(r'1\.\d+',fp):raise ValueError('expected Terraform plan format version 1.x')
    changes=plan.get('resource_changes',[])
    if not isinstance(changes,list) or len(changes)>100000:raise ValueError('invalid resource_changes')
    if not isinstance(pol,dict) or set(pol)!={'rules'} or not isinstance(pol['rules'],list) or not 1<=len(pol['rules'])<=1000:raise ValueError('expected 1–1000 rules')
    rules={}; ids=set()
    for r in pol['rules']:
        if not isinstance(r,dict) or not {'id','type','path','op'}<=r.keys():raise ValueError('invalid rule')
        op=r['op']
        if op not in ('exists','equals','minimum','deny_delete'):raise ValueError('invalid operator')
        if set(r)!=({'id','type','path','op','value'} if op in ('equals','minimum') else {'id','type','path','op'}):raise ValueError('invalid rule fields')
        for k in ('id','type'):
            if not isinstance(r[k],str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',r[k]):raise ValueError('invalid rule identifier or resource type')
        if r['id'] in ids:raise ValueError('duplicate rule id')
        ids.add(r['id']);p=[] if op=='deny_delete' and r['path']=='' else pointer(r['path'])
        if op=='minimum' and type(r['value']) not in (int,float):raise ValueError('minimum requires number')
        rules.setdefault(r['type'],[]).append((r,p))
    findings=[]; seen=set(); count=0; by={}
    for item in changes:
        if not isinstance(item,dict) or not isinstance(item.get('address'),str) or not isinstance(item.get('type'),str):raise ValueError('invalid resource address/type')
        address=item['address']; mode=item.get('mode','managed')
        if mode not in ('managed','data'):raise ValueError('unsupported resource mode')
        if address in seen:raise ValueError('duplicate resource address')
        seen.add(address)
        c=item.get('change'); acts=c.get('actions') if isinstance(c,dict) else None
        if acts not in (['no-op'],['create'],['update'],['delete'],['read'],['delete','create'],['create','delete']):raise ValueError('unsupported actions')
        if mode=='data':continue
        for r,p in rules.get(item['type'],[]):
            op=r['op']
            if op=='deny_delete':s='failed' if 'delete' in acts else 'passed'
            elif acts==['delete']:continue
            elif unknown(c.get('after_unknown'),p):s='unknown'
            else:
                v=lookup(c.get('after'),p)
                if v is MISSING:s='missing'
                elif op=='exists':s='passed'
                elif op=='equals':s='passed' if same(v,r['value']) else 'failed'
                else:s='passed' if type(v) in (int,float) and v>=r['value'] else 'failed'
            count+=1
            if count>500000:raise ValueError('over 500000 applicable rule evaluations')
            by[r['id']]=by.get(r['id'],0)+1
            if s!='passed':findings.append(dict(address=address,rule=r['id'],status=s))
    return dict(evaluations=count,findings=sorted(findings,key=lambda x:(x['address'],x['rule'])),unused_rules=sorted(ids-by.keys()))
def parse(s):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result:raise ValueError('duplicate JSON key')
            result[k]=v
        return result
    def numeric(v):
        raise ValueError('non-finite number')
    def floating(v):
        f=float(v)
        if not math.isfinite(f):return numeric(v)
        return f
    return json.loads(s,object_pairs_hook=pairs,parse_constant=numeric,parse_float=floating)
def read(s):
    if s=='-':b=sys.stdin.buffer.read(24000001)
    else:
        with open(s,'rb') as f:b=f.read(24000001)
    if len(b)>24000000:raise ValueError('JSON exceeds 24 MB')
    return parse(b)
def main():
    p=argparse.ArgumentParser(description='Offline Terraform plan policy gate')
    p.add_argument('plan');p.add_argument('rules');p.add_argument('--report-only',action='store_true')
    a=p.parse_args();print(CREDIT,file=sys.stderr)
    try:
        if a.plan==a.rules=='-':raise ValueError('only one input may use stdin')
        out=evaluate(read(a.plan),read(a.rules))
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print('input error: '+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True))
    return int(bool(out['findings'] or out['unused_rules']) and not a.report_only)
if __name__=='__main__':raise SystemExit(main())
