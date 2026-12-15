# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved expense and receipt amounts without inspecting private documents."""
import argparse,json,re,sys
from collections import Counter,defaultdict
from pathlib import Path
def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def word(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque ID")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def rows(x):
    if not isinstance(x,list) or len(x)>30000:raise ValueError("expected bounded array")
    return x
def minor(x):
    if type(x) is not int or not 0<=x<=10**12:raise ValueError("invalid minor-unit amount")
    return x
def audit(d):
    shape(d,"currency lines receipts");currency=field(d["currency"],r"[A-Z]{3}","invalid currency code")
    lines={}
    for x in rows(d["lines"]):
        shape(x,"line category minor");k=word(x["line"]);word(x["category"]);minor(x["minor"])
        if k in lines:raise ValueError("duplicate expense line")
        lines[k]=x
    if not lines:raise ValueError("no expense lines")
    seen=Counter(); receipts=defaultdict(list)
    for x in rows(d["receipts"]):
        shape(x,"line receipt minor");k=word(x["line"]);rid=word(x["receipt"]);amt=minor(x["minor"])
        if k not in lines:raise ValueError("receipt for unknown line")
        seen[rid]+=1;receipts[k].append((rid,amt))
    output=[]; categories=defaultdict(int)
    for k,line in sorted(lines.items()):
        rr=receipts[k];amt=line["minor"];total=sum(v for _,v in rr)
        reused=sorted({i for i,_ in rr if seen[i]>1}); findings=[]
        if not rr:findings.append("missing_receipts")
        if reused:findings.append("reused_receipts")
        if rr and total!=amt:findings.append("under_documented" if total<amt else "over_documented")
        if not findings:categories[line["category"]]+=amt
        output.append(dict(line=k,category=line["category"],claimed_minor=amt,listed_minor=total,reused=reused,findings=findings))
    return dict(currency=currency,supported_minor=sum(categories.values()),supported_categories=dict(categories),lines=output,review_needed=any(r["findings"] for r in output))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(r["review_needed"])
if __name__=="__main__":sys.exit(main())
