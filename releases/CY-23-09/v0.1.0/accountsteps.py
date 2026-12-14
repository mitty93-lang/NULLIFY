import argparse,json,re,sys
from datetime import datetime,timezone
STAGES=('reported','access_restored','sessions_reviewed','recovery_reviewed','closed')
def audit(rows):
    if not isinstance(rows,list) or len(rows)>50000: raise ValueError('expected a list of at most 50000 event records')
    groups={}
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'case','time','stage'}: raise ValueError('expected exactly case, time, stage')
        c,t,s=(row[k] for k in ('case','time','stage'))
        if not isinstance(c,str) or not re.fullmatch('[a-zA-Z0-9_-]{1,64}',c): raise ValueError('invalid case ID')
        if not isinstance(t,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)',t): raise ValueError('require an explicit timestamp offset and seconds')
        if s not in STAGES: raise ValueError('unknown stage')
        ts=datetime.fromisoformat(t.replace('Z','+00:00')).astimezone(timezone.utc)
        groups.setdefault(c,[]).append((ts,s))
    out=[]
    for c,events in sorted(groups.items()):
        events.sort()
        times=set(); accepted=[]; rejected=[]; seen=set()
        for ts,s in events:
            if ts in times: raise ValueError('ambiguous same-instant events within a case')
            times.add(ts)
            if s in seen: rejected.append({'stage':s,'reason':'duplicate_stage'})
            elif len(accepted)==len(STAGES) or s!=STAGES[len(accepted)]: rejected.append({'stage':s,'reason':'out_of_order'})
            else: accepted.append((ts,s));seen.add(s)
        n=len(accepted)
        out.append({'case':c,'state':accepted[-1][1] if n else None,'next_stage':STAGES[n] if n<len(STAGES) else None,'open':n<len(STAGES),'access_restoration_seconds':int((accepted[1][0]-accepted[0][0]).total_seconds()) if n>=2 else None,'unaccepted':rejected})
    return {'cases':out,'open_cases':sum(x['open'] for x in out)}
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o: raise ValueError('duplicate JSON key')
        o[k]=v
    return o
def main():
    p=argparse.ArgumentParser(description='AccountSteps | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
    p.add_argument('input'); a=p.parse_args()
    try:
        with open(a.input,'rb') as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024: raise ValueError('input exceeds 8 MiB')
        out=audit(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
    except (ValueError,OSError,OverflowError,RecursionError) as e:
        print('AccountSteps:',e,file=sys.stderr);return 2
    print(json.dumps(out,indent=2));return 0
if __name__=='__main__':sys.exit(main())
