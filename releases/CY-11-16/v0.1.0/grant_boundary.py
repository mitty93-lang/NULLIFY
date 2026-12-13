# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,csv,datetime as d,json,re,sys
from collections import defaultdict
CREDIT='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC'
ROLES={'read','write','admin'}
def instant(s):
    if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s): raise ValueError('expected UTC timestamp YYYY-MM-DDTHH:MM:SSZ')
    return d.datetime.fromisoformat(s)
def key(s):
    if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,160}',s): raise ValueError('invalid identifier')
    return s
def reconcile(doc,at):
    now=instant(at)
    if not isinstance(doc,dict) or set(doc)!={'grants','approvals'}: raise ValueError('expected grants and approvals arrays')
    by=defaultdict(list); seen=set()
    for kind in ('approvals','grants'):
        rows=doc[kind]
        if not isinstance(rows,list) or len(rows)>100000: raise ValueError(f'invalid {kind} array or over 100000 records')
        for r in rows:
            fields={'id','subject','resource','role'} | ({'from','until'} if kind=='approvals' else set())
            if not isinstance(r,dict) or set(r)!=fields: raise ValueError(f'invalid {kind} record fields')
            for f in ('id','subject','resource'): key(r[f])
            if r['role'] not in ROLES: raise ValueError('invalid role')
            if (kind,r['id']) in seen: raise ValueError('duplicate record ID')
            seen.add((kind,r['id']))
            if kind=='approvals':
                start,end=instant(r['from']),instant(r['until'])
                if end<=start: raise ValueError('approval end must follow start')
                k=(r['subject'],r['resource'],r['role'])
                if len(by[k])==1000: raise ValueError('over 1000 approvals per subject/resource/role')
                by[k].append((start,end,r['id']))
    result=[]
    for g in doc['grants']:
        rows=by[(g['subject'],g['resource'],g['role'])]
        ids=sorted(x[2] for x in rows if x[0]<=now<x[1])
        if ids: status='covered' if len(ids)==1 else 'overlapping_approvals'
        elif not rows: status='unapproved'
        elif all(x[1]<=now for x in rows): status='expired'
        elif all(x[0]>now for x in rows): status='not_yet_valid'
        else: status='between_approvals'
        result.append(dict(g,status=status,active_approval_ids=ids))
    result.sort(key=lambda g:(g['status']=='covered',g['id']))
    return {'as_of':at,'actionable':sum(g['status']!='covered' for g in result),'grants':result}
def loads(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError(f'duplicate JSON key: {k}')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs)
def main():
    p=argparse.ArgumentParser(description='Offline data-access approval reconciliation')
    p.add_argument('source',help='JSON file, or - for stdin')
    p.add_argument('--as-of',required=True)
    p.add_argument('--format',choices=['json','csv'],default='json')
    p.add_argument('--fail-on-findings',action='store_true')
    a=p.parse_args(); print(CREDIT+' — https://github.com/mitty93-lang/NULLIFY',file=sys.stderr)
    try:
        if a.source=='-': raw=sys.stdin.buffer.read(16000001)
        else:
            with open(a.source,'rb') as f: raw=f.read(16000001)
        if len(raw)>16000000: raise ValueError('input exceeds 16 MB')
        out=reconcile(loads(raw),a.as_of)
    except (ValueError,OSError,TypeError,RecursionError) as e:
        print(f'input error: {e}',file=sys.stderr); return 2
    if a.format=='json': print(json.dumps(out,sort_keys=True))
    else:
        fields=['id','subject','resource','role','status','active_approval_ids']
        w=csv.DictWriter(sys.stdout,fieldnames=fields,lineterminator='\n')
        w.writeheader()
        for g in out['grants']: w.writerow(dict(g,active_approval_ids=';'.join(g['active_approval_ids'])))
    return int(a.fail_on_findings and out['actionable']>0)
if __name__=='__main__': raise SystemExit(main())
