# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Compare declared requirement/control maps without making compliance judgments."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
IDENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}",re.ASCII)
MAX_BYTES = 32 * 1024 * 1024
MAX_ROWS = 60000

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k]=v
    return result

def read(path):
    p=Path(path)
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError("expected regular input file")
    fd=os.open(p,os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0)
               | getattr(os,"O_BINARY",0))
    with os.fdopen(fd,"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("expected regular input file")
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("input exceeds 32 MiB")
    return json.loads(raw,object_pairs_hook=unique),hashlib.sha256(raw).hexdigest()

def ident(v):
    if type(v) is not str or not IDENT.fullmatch(v):
        raise ValueError("invalid opaque identifier")
    return v

def fields(record, names):
    if type(record) is not dict or set(record)!=set(names.split()):
        raise ValueError("unexpected input fields")

def seq(v):
    if type(v) is not list or len(v)>MAX_ROWS:
        raise ValueError("expected at most 60,000 rows per array")
    return v

def named(items):
    result={}
    for item in seq(items):
        fields(item,"id title")
        key=ident(item["id"]); title=item["title"]
        if key in result or type(title) is not str or not 0<len(title)<=300 or not all(c.isprintable() for c in title):
            raise ValueError("duplicate identifier or invalid title")
        result[key]=title
    return result

def decode(doc):
    fields(doc,"schema framework revision requirements controls links")
    if doc["schema"]!="crosswalk-delta.input.v1":
        raise ValueError("unknown schema")
    r=named(doc["requirements"]); c=named(doc["controls"])
    edges={}
    for item in seq(doc["links"]):
        fields(item,"requirement control relation evidence_ref")
        q,k=ident(item["requirement"]),ident(item["control"])
        rel=item["relation"]; evidence=ident(item["evidence_ref"])
        if q not in r or k not in c or (q,k) in edges or rel not in ("direct","supporting"):
            raise ValueError("unknown mapping endpoint, duplicate mapping or invalid relation")
        edges[q,k]=(rel,evidence)
    return ident(doc["framework"]),ident(doc["revision"]),r,c,edges

def derive(requirements,edges):
    grouped=defaultdict(dict)
    for (q,c),v in edges.items():
        grouped[q][c]=v[0]
    labels={}
    for requirement in requirements:
        original=grouped[requirement]
        direct=sorted(c for c,v in original.items() if v=="direct")
        support=sorted(c for c,v in original.items() if v=="supporting")
        labels[requirement]={"state":"direct" if direct else "supporting_only" if support else "unmapped",
                             "direct":direct,"supporting":support}
    return labels

def compare(before_doc,after_doc):
    f,bv,breq,bctl,ble=decode(before_doc)
    f2,av,areq,actl,ale=decode(after_doc)
    if f!=f2 or bv==av:
        raise ValueError("compare distinct revisions of one declared framework")
    def changed(a,b):
        return {"added":sorted(b.keys()-a.keys()),"removed":sorted(a.keys()-b.keys()),
                "retitled":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k])}
    old,new=derive(breq,ble),derive(areq,ale)
    link_changes=[]
    affected=defaultdict(set)
    for x in sorted(ble.keys()|ale.keys()):
        a,b=ble.get(x),ale.get(x)
        if a==b:
            continue
        q,c=x
        affected[c].add(q)
        link_changes.append({"requirement":q,"control":c,
                             "before":dict(zip(("relation","evidence_ref"),a)) if a else None,
                             "after":dict(zip(("relation","evidence_ref"),b)) if b else None})
    ctrl=changed(bctl,actl)
    for q,c in sorted(ble.keys()|ale.keys()):
        if c in affected or bctl.get(c)!=actl.get(c):
            affected[c].add(q)
    states=("direct","supporting_only","unmapped")
    severity=dict(zip(states,range(3)))
    coverage=[]
    summary=dict.fromkeys(states,0)
    review=0
    for q in sorted(breq.keys() | areq.keys()):
        prev,current=old.get(q),new.get(q)
        if current:
            summary[current["state"]]+=1
        needs=(current is not None and (current["state"]!="direct" and prev is None
               or prev is not None and severity[current["state"]]>severity[prev["state"]]))
        if prev!=current or needs:
            coverage.append({"requirement":q,"before":prev,"after":current,"review":needs})
        review+=needs
    return {"schema":"crosswalk-delta.report.v1","framework":f,"from_revision":bv,"to_revision":av,
            "requirements":changed(breq,areq),"controls":ctrl,"links":link_changes,
            "requirements_by_changed_control":{k:sorted(v) for k,v in sorted(affected.items())},
            "coverage_changes":coverage,"current_coverage":summary,"new_review_items":review}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--format",choices=("json","csv"),default="json")
    p.add_argument("--require-no-regression",action="store_true")
    a=p.parse_args(argv)
    try:
        b,bh=read(a.before);d,dh=read(a.after)
        report=compare(b,d)
        if a.format=="json":
            report["input_sha256"]={"before":bh,"after":dh}
            print(json.dumps(report,sort_keys=True,indent=2))
        else:
            cols=("requirement","from_state","to_state","review")
            w=csv.writer(sys.stdout,lineterminator="\n")
            w.writerow(cols)
            for row in report["coverage_changes"]:
                w.writerow((row["requirement"],row["before"]["state"] if row["before"] else "",
                            row["after"]["state"] if row["after"] else "",str(row["review"]).lower()))
    except (OSError,ValueError,TypeError,RecursionError) as exc:
        p.exit(2,f"{exc}\n")
    return 3 if a.require_no_regression and report["new_review_items"] else 0

if __name__=="__main__":
    raise SystemExit(main())
