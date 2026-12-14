import json, argparse, sys, re
from collections import deque

def schedule(d):
    if not isinstance(d,dict) or set(d)!={'sessions','people'}: raise ValueError('expected sessions and people')
    def load(rows, keys):
        if not isinstance(rows,list) or len(rows)>5000: raise ValueError('invalid row list')
        out={}
        for x in rows:
            if not isinstance(x,dict) or set(x)!=keys or not isinstance(x['id'],str) or not re.fullmatch('[A-Za-z0-9_.-]{1,64}',x['id']) or x['id'] in out: raise ValueError('invalid or duplicate ID or fields')
            out[x['id']]=x
        return out
    s=load(d['sessions'],{'id','seats'})
    p=load(d['people'],{'id','available'})
    for x in s.values():
        if type(x['seats']) is not int or not 0<=x['seats']<=5000: raise ValueError('invalid capacity')
    for x in p.values():
        a=x['available']
        if not isinstance(a,list) or any(not isinstance(y,str) or y not in s for y in a) or len(set(a))!=len(a): raise ValueError('invalid available session list')
    if sum(len(x['available']) for x in p.values())>100000: raise ValueError('too many availability edges')
    held={sid:set() for sid in s}; result={}
    for person in sorted(p):
        parents={('p',person):None}; queue=deque([('p',person)])
        slot=None
        while queue and slot is None:
            node=queue.popleft(); kind,k=node
            if kind=='s' and len(held[k])<s[k]['seats']:
                slot=node; break
            children=(('s',i) for i in sorted(p[k]['available'])) if kind=='p' else (('p',i) for i in sorted(held[k]))
            for child in children:
                if child not in parents: parents[child]=node; queue.append(child)
        while slot is not None:
            _,sid=slot; prev=parents[slot]; _,who=prev
            if who in result: held[result[who]].remove(who)
            result[who]=sid; held[sid].add(who)
            slot=parents[prev]
    return {'assignments':dict(sorted(result.items())), 'unscheduled':{i:'capacity' if p[i]['available'] else 'no_availability' for i in sorted(p) if i not in result}, 'seats_remaining':{i:s[i]['seats']-len(held[i]) for i in sorted(s)}}

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate JSON key')
        out[k]=v
    return out

def main():
    ap=argparse.ArgumentParser(description='SeatWeave | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
    ap.add_argument('input')
    ns=ap.parse_args()
    try:
        with open(ns.input,'rb') as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024: raise ValueError('input exceeds 8 MiB')
        out=schedule(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
    except (ValueError,OSError,RecursionError) as e:
        print('SeatWeave:',e,file=sys.stderr); return 2
    print(json.dumps(out,indent=2)); return 0

if __name__=='__main__': sys.exit(main())
