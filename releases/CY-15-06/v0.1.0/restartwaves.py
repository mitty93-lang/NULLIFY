import argparse,json,re,sys
from collections import defaultdict
from heapq import heapify,heappop,heappush

def plan(rows,lanes):
    if type(lanes) is not int or not 1<=lanes<=100: raise ValueError('lanes must be between 1 and 100')
    if not isinstance(rows,list) or len(rows)>20000: raise ValueError('expected up to 20000 service records')
    records={}
    for r in rows:
        if not isinstance(r,dict) or set(r)!={'service','priority','cleared','requires'}: raise ValueError('invalid service fields')
        k,p,c,d=(r[x] for x in ('service','priority','cleared','requires'))
        if not isinstance(k,str) or not re.fullmatch('[A-Za-z0-9_-]{1,64}',k) or k in records: raise ValueError('invalid or duplicate service')
        if type(p) is not int or not 0<=p<=99 or type(c) is not bool or not isinstance(d,list) or any(not isinstance(i,str) for i in d) or len(d)!=len(set(d)): raise ValueError('invalid priority, clearance, or dependencies')
        records[k]=r
    if sum(len(r['requires']) for r in records.values())>100000: raise ValueError('too many dependencies')
    children=defaultdict(list); counts={}
    for k,r in records.items():
        counts[k]=len(r['requires'])
        for d in r['requires']:
            if d not in records or d==k: raise ValueError('unknown or self-referencing dependency')
            children[d].append(k)
    q=[k for k in counts if not counts[k]]; degrees=counts.copy(); topo=[]
    while q:
        k=q.pop();topo.append(k)
        for d in children[k]:
            degrees[d]-=1
            if not degrees[d]:q.append(d)
    if len(topo)!=len(records): raise ValueError('dependency cycle')
    blocked={}
    for k in topo:
        why=sorted(d for d in records[k]['requires'] if d in blocked)
        if not records[k]['cleared'] or why: blocked[k]={'own_clearance_missing':not records[k]['cleared'],'blocked_dependencies':why}
    ready=[(records[k]['priority'],k) for k in records if not counts[k] and k not in blocked];heapify(ready);waves=[]
    while ready:
        wave=[heappop(ready)[1] for _ in range(min(lanes,len(ready)))];waves.append(wave)
        for k in wave:
            for d in children[k]:
                counts[d]-=1
                if not counts[d] and d not in blocked: heappush(ready,(records[d]['priority'],d))
    return {'waves':waves,'blocked':dict(sorted(blocked.items())),'planned_services':sum(map(len,waves))}

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate JSON key')
        out[k]=v
    return out

def main():
    p=argparse.ArgumentParser(description='RestartWaves | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
    p.add_argument('input');p.add_argument('--lanes',type=int,default=2);a=p.parse_args()
    try:
        with open(a.input,'rb') as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024: raise ValueError('input exceeds 8 MiB')
        out=plan(json.loads(raw.decode('utf-8'),object_pairs_hook=unique),a.lanes)
    except (ValueError,OSError,RecursionError) as e:
        print('RestartWaves:',e,file=sys.stderr);return 2
    print(json.dumps(out,indent=2));return 0
if __name__=='__main__':sys.exit(main())
