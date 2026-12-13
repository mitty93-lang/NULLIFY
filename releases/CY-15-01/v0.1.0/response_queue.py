# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,heapq,json,re,sys
CREDIT='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ts(x):
    if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
    return dt.datetime.fromisoformat(x)
def label(s):
    if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@-]{1,100}',s):raise ValueError('invalid incident, task or owner identifier')
    return s
def coordinate(doc,asof):
    at=ts(asof)
    if not isinstance(doc,dict) or set(doc)!={'incident','tasks'}:raise ValueError('expected incident and tasks')
    incident=label(doc['incident']);tasks=doc['tasks']
    if not isinstance(tasks,list) or not 1<=len(tasks)<=50000:raise ValueError('expected 1–50000 tasks')
    by={}; downstream={}; indeg={}
    for x in tasks:
        if not isinstance(x,dict) or set(x)!={'id','owner','title','priority','due','depends_on','completed'}:raise ValueError('invalid task fields')
        k=label(x['id']);label(x['owner'])
        if k in by:raise ValueError('duplicate task: '+k)
        if not isinstance(x['title'],str) or not 1<=len(x['title'])<=200 or any(ord(c)<32 for c in x['title']):raise ValueError('invalid title')
        if type(x['priority']) is not int or not 1<=x['priority']<=5:raise ValueError('priority must be integer 1–5')
        due=ts(x['due']); completed=None if x['completed'] is None else ts(x['completed'])
        if completed is not None and completed>at:raise ValueError('completion after report time: '+k)
        deps=x['depends_on']
        if not isinstance(deps,list) or len(deps)>100:raise ValueError('invalid dependencies')
        inp=[label(v) for v in deps]
        if len(set(inp))!=len(inp):raise ValueError('duplicate dependency: '+k)
        by[k]=(x,due,completed);downstream[k]=[];indeg[k]=len(inp)
    for k,(x,_,done) in by.items():
        for v in x['depends_on']:
            if v not in by:raise ValueError('missing dependency '+v+' for '+k)
            other=by[v][2]
            if done is not None and (other is None or other>done):raise ValueError('completion precedes dependency: '+k)
            downstream[v].append(k)
    heap=[k for k in by if indeg[k]==0];heapq.heapify(heap);seen=0
    while heap:
        k=heapq.heappop(heap);seen+=1
        for n in downstream[k]:
            indeg[n]-=1
            if indeg[n]==0:heapq.heappush(heap,n)
    if seen!=len(by):raise ValueError('dependency cycle')
    queues={'ready':[],'waiting':[],'done':[]}; owners={}
    for k,(x,due,done) in by.items():
        wait=sorted(v for v in x['depends_on'] if by[v][2] is None)
        state='done' if done is not None else ('waiting' if wait else 'ready')
        overdue=done is None and due<at
        row={**x,'depends_on':sorted(x['depends_on']),'waiting_on':wait,'overdue':overdue}
        queues[state].append(row)
        tally=owners.setdefault(x['owner'],dict(ready=0,waiting=0,done=0,overdue=0))
        tally[state]+=1;tally['overdue']+=int(overdue)
    for rows in queues.values():rows.sort(key=lambda x:(not x['overdue'],x['priority'],x['due'],x['id']))
    return dict(incident=incident,as_of=asof,owners=owners,**queues)
def parse(s):
    def pairs(items):
        o={}
        for k,v in items:
            if k in o:raise ValueError('duplicate JSON key '+k)
            o[k]=v
        return o
    return json.loads(s,object_pairs_hook=pairs)
def main():
    p=argparse.ArgumentParser(description='Offline incident response handoff coordinator')
    p.add_argument('source');p.add_argument('--as-of',required=True)
    p.add_argument('--format',choices=['json','text'],default='json')
    p.add_argument('--fail-overdue',action='store_true')
    a=p.parse_args();print(CREDIT,file=sys.stderr)
    try:
        if a.source=='-': raw=sys.stdin.buffer.read(16000001)
        else:
            with open(a.source,'rb') as f:raw=f.read(16000001)
        if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
        o=coordinate(parse(raw),a.as_of)
    except (OSError,ValueError,RecursionError) as e:
        print('input error: '+str(e),file=sys.stderr);return 2
    if a.format=='json':print(json.dumps(o,sort_keys=True,ensure_ascii=True))
    else:
        print(f"{o['incident']} — {o['as_of']}")
        for state in ('ready','waiting','done'):
            print(f"{state.upper()} ({len(o[state])})")
            for x in o[state]:
                overdue=' OVERDUE' if x['overdue'] else ''
                waiting='; waiting on '+', '.join(x['waiting_on']) if x['waiting_on'] else ''
                title=''.join(c if c.isprintable() else repr(c)[1:-1] for c in x['title'])
                print(f"  {x['id']} [{x['owner']}, P{x['priority']}] {title}; due {x['due']}{overdue}{waiting}")
    return int(a.fail_overdue and any(x['overdue'] for x in o['owners'].values()))
if __name__=='__main__':raise SystemExit(main())
