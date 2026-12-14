"""Build a local training renewal queue from saved role and completion records."""
import argparse,datetime,hashlib,json,re,sys
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}",x):raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("use YYYY-MM-DD")
    return datetime.date.fromisoformat(x)
def integer(x,lo,hi):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def object_fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def review(d):
    object_fields(d,"as_of roles courses people completions")
    now=day(d["as_of"])
    policies={}
    for m in ("roles","courses","people"):
        if not isinstance(d[m],dict) or not 1<=len(d[m])<=20000:raise ValueError("invalid mapping")
    for k,x in d["courses"].items():
        object_fields(x,"version valid_days")
        policies[ident(k)]=(integer(x["version"],1,100000),integer(x["valid_days"],1,3660))
    roles={}
    for k,x in d["roles"].items():
        if not isinstance(x,list) or not 1<=len(x)<=200:raise ValueError("invalid role assignment")
        lessons=[ident(v) for v in x]
        if len(set(lessons))!=len(lessons) or set(lessons)-policies.keys():raise ValueError("unknown or repeated course")
        roles[ident(k)]=sorted(lessons)
    people={ident(k):ident(v) for k,v in d["people"].items()}
    if set(people.values())-roles.keys():raise ValueError("unknown role")
    saved={}
    if not isinstance(d["completions"],list) or len(d["completions"])>40000:raise ValueError("invalid completions")
    seen=set()
    for x in d["completions"]:
        object_fields(x,"person course version date")
        p,c,v,a=ident(x["person"]),ident(x["course"]),integer(x["version"],1,100000),day(x["date"])
        key=(p,c,v,a)
        if p not in people or c not in policies or a>now or v>policies[c][0] or key in seen:
            raise ValueError("unknown, future or duplicate completion")
        seen.add(key)
        saved[p,c,v]=max(a,saved.get((p,c,v),a))
    historical={(p,c) for p,c,v in saved}
    assignments=[]
    for p,role in sorted(people.items()):
        for c in roles[role]:
            v,n=policies[c]
            done=saved.get((p,c,v))
            state=("current" if (now-done).days<n else "expired") if done else "superseded" if (p,c) in historical else "missing"
            assignments.append({"person":p,"role":role,"course":c,"version":v,"state":state,
                                "due":(done+datetime.timedelta(days=n)).isoformat() if done else None})
            if len(assignments)>150000: raise ValueError("too many assignments")
    return {"schema":"lesson-route/v1","as_of":now.isoformat(),"assignments":assignments,
            "needs_action":sum(r["state"]!="current" for r in assignments)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    p.add_argument("records",type=Path)
    try:
        with p.parse_args().records.open("rb") as f:b=f.read(8*1024*1024+1)
        if len(b)>8*1024*1024:raise ValueError("oversized record")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True))
        return int(o["needs_action"]>0)
    except (ValueError,OSError,OverflowError,RecursionError) as e:
        print("LessonRoute: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
