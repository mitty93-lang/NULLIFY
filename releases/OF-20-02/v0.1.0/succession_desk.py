"""Reconcile approved interim leadership decisions with successor receipt records."""
import argparse, datetime as dt, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")
DATE=re.compile(r"\d{4}-\d{2}-\d{2}")
MAX=8*1024*1024

def obj(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):
        raise ValueError("expected keys "+keys)
def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not DATE.fullmatch(x):
        raise ValueError("use YYYY-MM-DD")
    return dt.date.fromisoformat(x)
def version(x):
    if type(x) is not int or not 1<=x<=1000000:
        raise ValueError("invalid revision")
    return x
def rows(x):
    if not isinstance(x,list) or len(x)>40000:
        raise ValueError("invalid row count")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError("duplicate JSON key")
        d[k]=v
    return d

def review(root):
    obj(root,"as_of decisions acknowledgements")
    at=day(root["as_of"])
    records={}
    latest={}
    for x in rows(root["decisions"]):
        obj(x,"id revision dated state successor due reference")
        key=ident(x["id"]); rev=version(x["revision"]); date=day(x["dated"])
        due=day(x["due"])
        if date>at or due<date or (key,rev) in records:
            raise ValueError("future decision, reversed deadline or duplicate revision")
        if x["state"] not in ("open","closed","draft"):
            raise ValueError("invalid decision state")
        ident(x["successor"]); ident(x["reference"])
        records[key,rev]=x
        if x["state"]!="draft" and (key not in latest or rev>latest[key]):
            latest[key]=rev
    if not records:
        raise ValueError("empty register")
    chronological={}
    for key,rev in sorted(records):
        date=day(records[key,rev]["dated"])
        if key in chronological and date<chronological[key]:
            raise ValueError("revision dates run backwards")
        chronological[key]=date
    acks={}
    for x in rows(root["acknowledgements"]):
        obj(x,"id revision successor accepted reference")
        key=(ident(x["id"]),version(x["revision"]))
        accepted=day(x["accepted"])
        ident(x["successor"]);ident(x["reference"])
        if key not in records or key in acks or accepted>at:
            raise ValueError("unknown, duplicate or future acknowledgement")
        acks[key]=x
    result=[]
    for key,r in sorted(latest.items()):
        data=records[key,r]
        if data["state"]=="closed":
            continue
        ack=acks.get((key,r))
        flags=[]
        if not ack:
            flags.append("current_revision_not_acknowledged")
        else:
            if ack["successor"]!=data["successor"]:
                flags.append("wrong_receiving_owner")
            if day(ack["accepted"])<day(data["dated"]):
                flags.append("acknowledgement_precedes_decision")
        if day(data["due"])<at:
            flags.append("deadline_passed")
        result.append({"id":key,"revision":r,"successor":data["successor"],"decision_record":data["reference"],
                       "due":data["due"],"flags":flags,"recorded_acknowledgement":ack["reference"] if ack else None,
                       "disposition":"review" if flags else "ready"})
    by=Counter(x["disposition"] for x in result)
    return {"schema":"succession-desk/v1","as_of":at.isoformat(),"dispositions":dict(by),"open_decisions":result,
            "draft_only_items":len(set(chronological)-set(latest))}
def main():
    ap=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    ap.add_argument("export",type=Path)
    a=ap.parse_args()
    try:
        with a.export.open("rb") as f:
            b=f.read(MAX+1)
        if len(b)>MAX:
            raise ValueError("input exceeds 8 MiB")
        o=review(json.loads(b.decode("utf-8"),object_pairs_hook=unique))
        o["input_sha256"]=hashlib.sha256(b).hexdigest()
    except (ValueError,OSError,RecursionError) as exc:
        print("SuccessionDesk: "+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(o,indent=2,sort_keys=True))
    return int(o["dispositions"].get("review",0)>0 or o["draft_only_items"]>0)
if __name__=="__main__":
    sys.exit(main())
