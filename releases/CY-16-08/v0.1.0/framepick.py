import argparse,hashlib,json,sys,re
from collections import defaultdict
def select(d):
    if not isinstance(d,dict) or set(d)!={'seed','limits','items'}:raise ValueError('invalid document')
    seed,limits,items=(d[k] for k in ('seed','limits','items'))
    def label(x):return isinstance(x,str) and bool(re.fullmatch('[a-zA-Z0-9._-]{1,80}',x))
    if not label(seed) or not isinstance(limits,dict) or len(limits)>1000 or any(not label(k) or type(v) is not int or not 0<=v<=50000 for k,v in limits.items()) or not isinstance(items,list) or len(items)>50000:raise ValueError('invalid seed, limits or items')
    groups=defaultdict(list);seen=set()
    for r in items:
        if not isinstance(r,dict) or set(r)!={'stratum','id'} or not label(r['stratum']) or not label(r['id']):raise ValueError('invalid item')
        s,k=r['stratum'],r['id']
        if s not in limits or (s,k) in seen:raise ValueError('undeclared stratum or duplicate item')
        seen.add((s,k));groups[s].append(k)
    def rank(s,k):return hashlib.sha256(('FramePick-v1\0'+seed+'\0'+s+'\0'+k).encode()).hexdigest(),k
    out={}
    for s,limit in sorted(limits.items()):
        rows=groups[s];order=sorted(rows,key=lambda k:rank(s,k))
        out[s]={'population':len(rows),'requested':limit,'shortfall':max(0,limit-len(rows)),'selected':order[:limit]}
    frame=json.dumps([[s,sorted(groups[s])] for s in sorted(limits)],separators=(',',':')).encode()
    return {'scheme':'FramePick-v1','seed':seed,'frame_sha256':hashlib.sha256(frame).hexdigest(),'strata':out}
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key')
        d[k]=v
    return d
def main():
    p=argparse.ArgumentParser(description='FramePick | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
    p.add_argument('input'); a=p.parse_args()
    try:
        with open(a.input,'rb') as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError('input exceeds 8 MiB')
        result=select(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
    except (ValueError,OSError,RecursionError) as e:
        print('FramePick:',e,file=sys.stderr);return 2
    print(json.dumps(result,indent=2));return 0
if __name__=='__main__':sys.exit(main())
