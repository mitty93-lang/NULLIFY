"""Produce internal public-standards release and comment-window register from explicit records."""
import argparse, datetime, hashlib, json, re, sys
from pathlib import Path
def day(s):
    if not isinstance(s,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",s):
        raise ValueError("date must be YYYY-MM-DD")
    return datetime.date.fromisoformat(s)
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):
        raise ValueError("invalid record reference")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError("duplicate field")
        d[k]=v
    return d
def review(doc):
    if not isinstance(doc,dict) or set(doc)!={"as_of","versions"}: raise ValueError("invalid register")
    asof=day(doc["as_of"])
    rows=doc["versions"]
    if not isinstance(rows,list) or not 1<=len(rows)<=25000: raise ValueError("invalid record count")
    by={}
    for x in rows:
        if not isinstance(x,dict) or set(x)!={"spec","version","published","schema","document","supersedes","comment_until"}:
            raise ValueError("invalid version record")
        k=ident(x["spec"]); v=x["version"]
        ident(x["schema"]);ident(x["document"])
        if type(v) is not int or not 1<=v<=25000 or (k,v) in by:
            raise ValueError("invalid or duplicate version")
        by[k,v]=x
    latest={}
    drafts=[]
    for (k,v),x in sorted(by.items()):
        prev=x["supersedes"]
        if v==1:
            if prev is not None: raise ValueError("first record must not supersede")
        elif type(prev) is not int or prev!=v-1 or (k,prev) not in by or by[k,prev]["published"] is None:
            raise ValueError("missing published predecessor")
        if x["published"] is None:
            status="no_window" if x["comment_until"] is None else "open" if asof<=day(x["comment_until"]) else "closed"
            drafts.append(dict(x,status=status))
            continue
        p=day(x["published"])
        if p>asof or (v>1 and p<day(by[k,prev]["published"])): raise ValueError("publication dates are inconsistent")
        if x["comment_until"] is not None and day(x["comment_until"])>p:
            raise ValueError("publication precedes declared comment deadline")
        latest[k]=x
    return {"schema":"spec-window/v1","as_of":asof.isoformat(),"current":list(latest.values()),"drafts":drafts}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    p.add_argument("register",type=Path)
    try:
        with p.parse_args().register.open("rb") as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024: raise ValueError("oversized register")
        o=review(json.loads(raw.decode(),object_pairs_hook=unique))
        o["input_sha256"]=hashlib.sha256(raw).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True))
    except (ValueError,OSError,RecursionError) as e:
        print("SpecWindow: "+str(e),file=sys.stderr)
        return 2
    return 0
if __name__=="__main__": sys.exit(main())
