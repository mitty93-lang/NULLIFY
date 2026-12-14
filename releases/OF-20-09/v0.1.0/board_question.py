"""Generate an internal audit committee question docket from approved risk records."""
import argparse, datetime, hashlib,json,re,sys
from pathlib import Path
QUESTIONS={"owner_missing":"Who accepts accountability for this item?",
           "evidence_missing":"What current evidence supports the risk assessment?",
           "evidence_stale":"When will the evidence refresh be ready?",
           "response_missing":"What decision or follow-up does management propose?",
           "response_stale":"Does management reaffirm its response in light of newer evidence?",
           "response_unapproved":"Who will review management's response before the board meeting?"}
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}",x):raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("use YYYY-MM-DD")
    return datetime.date.fromisoformat(x)
def integer(x,a,b):
    if type(x) is not int or not a<=x<=b:raise ValueError("invalid integer")
    return x
def exact(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def review(d):
    exact(d,"as_of max_age_days material_threshold risks")
    now=day(d["as_of"]); limit=integer(d["max_age_days"],0,3660);th=integer(d["material_threshold"],1,5)
    if not isinstance(d["risks"],list) or not 1<=len(d["risks"])<=25000:raise ValueError("invalid risk count")
    seen=set(); out=[]; material=0
    for r in d["risks"]:
        exact(r,"id severity owner evidence_date response")
        k=ident(r["id"]); severity=integer(r["severity"],1,5)
        if k in seen:raise ValueError("duplicate risk")
        seen.add(k)
        owner=r["owner"] if r["owner"] is None else ident(r["owner"])
        evidence=None if r["evidence_date"] is None else day(r["evidence_date"])
        if evidence is not None and evidence>now:raise ValueError("future evidence")
        rr=r["response"]; response=None
        flags=[]
        if owner is None:flags.append("owner_missing")
        if evidence is None:flags.append("evidence_missing")
        elif (now-evidence).days>limit:flags.append("evidence_stale")
        if rr is None:flags.append("response_missing")
        else:
            exact(rr,"dated approved record")
            response=ident(rr["record"]); dated=day(rr["dated"])
            if type(rr["approved"]) is not bool or dated>now:raise ValueError("invalid response date or status")
            if not rr["approved"]:flags.append("response_unapproved")
            if evidence is not None and dated<evidence:flags.append("response_stale")
        if severity>=th:
            material+=1
            if flags:out.append({"risk":k,"severity":severity,"owner":owner,"response_record":response,
                    "questions":[{"reason":q,"text":QUESTIONS[q]} for q in flags]})
    out.sort(key=lambda r:(-r["severity"],r["risk"]))
    return {"schema":"board-question/v1","as_of":now.isoformat(),"material_risks":material,"docket":out}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    p.add_argument("records",type=Path)
    try:
        with p.parse_args().records.open("rb") as f:b=f.read(8*1024*1024+1)
        if len(b)>8*1024*1024:raise ValueError("oversized input")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True))
        return int(bool(o["docket"]))
    except (ValueError,OSError,RecursionError) as e:
        print("BoardQuestion: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
