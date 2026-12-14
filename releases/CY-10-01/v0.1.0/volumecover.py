import argparse,json,sys,re
from datetime import date

def report(d):
    if not isinstance(d,dict) or set(d)!={'as_of','max_backup_age_days','volumes'}: raise ValueError('invalid document fields')
    def day(x):
        if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',x): raise ValueError('date must be YYYY-MM-DD')
        return date.fromisoformat(x)
    asof=day(d['as_of']); age=d['max_backup_age_days']; rows=d['volumes']
    if type(age) is not int or not 0<=age<=3650 or not isinstance(rows,list) or len(rows)>50000: raise ValueError('invalid age threshold or volumes')
    out=[];keys=set();counts={}
    for x in rows:
        if not isinstance(x,dict) or set(x)!={'account','volume','encrypted','latest_backup'}: raise ValueError('invalid volume fields')
        a,k,e,b=(x[i] for i in ('account','volume','encrypted','latest_backup'))
        if any(not isinstance(v,str) or not re.fullmatch('[A-Za-z0-9._-]{1,80}',v) for v in (a,k)) or (a,k) in keys: raise ValueError('invalid or duplicate volume identity')
        keys.add((a,k))
        if e is not None and type(e) is not bool: raise ValueError('invalid encryption state')
        days=(asof-day(b)).days if b is not None else None
        if days is not None and days<0: raise ValueError('backup timestamp is after as_of')
        issues=[]
        if e is None: issues.append('encryption_unknown')
        elif not e: issues.append('not_encrypted')
        if days is None: issues.append('backup_not_observed')
        elif days>age: issues.append('backup_stale')
        for i in issues: counts[i]=counts.get(i,0)+1
        out.append({'account':a,'volume':k,'backup_age_days':days,'issues':issues})
    return {'as_of':d['as_of'],'volumes_checked':len(out),'volumes_to_review':sum(bool(r['issues']) for r in out),'issue_counts':dict(sorted(counts.items())),'volumes':sorted(out,key=lambda z:(z['account'],z['volume']))}

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate JSON key')
        out[k]=v
    return out
def main():
    a=argparse.ArgumentParser(description='VolumeCover | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
    a.add_argument('export'); p=a.parse_args()
    try:
        with open(p.export,'rb') as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024: raise ValueError('input exceeds 8 MiB')
        r=report(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
    except (ValueError,OSError,RecursionError) as e:
        print('VolumeCover:',e,file=sys.stderr);return 2
    print(json.dumps(r,indent=2));return 0
if __name__=='__main__':sys.exit(main())
