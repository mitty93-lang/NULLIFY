"""Reconcile administrative renewal milestones without interpreting contracts."""
import argparse, datetime as dt, hashlib, json, re, sys
from pathlib import Path
AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")
DATE=re.compile(r"\d{4}-\d{2}-\d{2}")
MAX=4*1024*1024

def fields(row,keys):
    if not isinstance(row,dict) or set(row)!=set(keys.split()):
        raise ValueError("expected fields "+keys)
def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not DATE.fullmatch(x):
        raise ValueError("use YYYY-MM-DD")
    return dt.date.fromisoformat(x)
def integer(x,lo,hi):
    if type(x) is not int or not lo<=x<=hi:
        raise ValueError("integer outside limits")
    return x
def pairs(x):
    d={}
    for k,v in x:
        if k in d:
            raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def sequence(x,hi):
    if not isinstance(x,list) or not 1<=len(x)<=hi:
        raise ValueError("list count outside limits")
    return x
def reconcile(root):
    fields(root,"as_of near_days renewals")
    today=day(root["as_of"])
    near=integer(root["near_days"],0,365)
    seen=set()
    out=[]
    for r in sequence(root["renewals"],12000):
        fields(r,"id owner expiration tasks")
        uid,owner=ident(r["id"]),ident(r["owner"])
        if uid in seen:
            raise ValueError("duplicate renewal ID")
        seen.add(uid)
        end=day(r["expiration"])
        task_ids=set()
        scheduled=[]
        for t in sequence(r["tasks"],64):
            fields(t,"id lead_days completed_on record")
            tid=ident(t["id"])
            if tid in task_ids:
                raise ValueError("duplicate task ID")
            task_ids.add(tid)
            due=end-dt.timedelta(days=integer(t["lead_days"],0,730))
            finished=None if t["completed_on"] is None else day(t["completed_on"])
            if finished is not None:
                ref=ident(t["record"])
                if finished>today:
                    raise ValueError("future completion relative to as_of")
                status="done_late" if finished>due else "done"
            else:
                if t["record"] is not None:
                    raise ValueError("pending task has completion record")
                ref=None
                delta=(due-today).days
                status="overdue" if delta<0 else "due_soon" if delta<=near else "scheduled"
            scheduled.append({"task":tid,"due":due.isoformat(),"status":status,
                              "completed_on":t["completed_on"],"record":ref})
        out.append({"renewal":uid,"owner":owner,"expiration":end.isoformat(),
                    "elapsed_calendar_expiration":end<today,
                    "tasks":sorted(scheduled,key=lambda x:(x["due"],x["task"]))})
    out.sort(key=lambda x:(x["expiration"],x["renewal"]))
    overdue=sum(t["status"]=="overdue" for r in out for t in r["tasks"])
    return {"schema":"renewal-desk/v1","as_of":today.isoformat(),"overdue_tasks":overdue,"renewals":out}
def main():
    ap=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    ap.add_argument("register",type=Path)
    a=ap.parse_args()
    try:
        with a.register.open("rb") as f:
            raw=f.read(MAX+1)
        if len(raw)>MAX:
            raise ValueError("input exceeds 4 MiB")
        result=reconcile(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (ValueError,OverflowError,OSError,RecursionError) as e:
        print("RenewalDesk: "+str(e),file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return int(result["overdue_tasks"]>0)
if __name__=="__main__":
    sys.exit(main())
