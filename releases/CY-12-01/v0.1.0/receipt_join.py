# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Correlate opaque receipt metadata from two approved SIEM feeds."""
import argparse,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("expected opaque label")
    return x
def integer(x,a,b):
    if type(x) is not int or not a<=x<=b:raise ValueError("invalid timestamp or tolerance")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def index(rows):
    if not isinstance(rows,list) or len(rows)>50000:raise ValueError("invalid event list")
    out={}
    for r in rows:
        fields(r,"receipt time class_id");k=ident(r["receipt"])
        if k in out:raise ValueError("duplicate receipt")
        out[k]=(integer(r["time"],0,4102444800),ident(r["class_id"]))
    return out
def correlate(x):
    fields(x,"max_skew_seconds source_a source_b")
    limit=integer(x["max_skew_seconds"],0,86400)
    a,b=map(index,(x["source_a"],x["source_b"]))
    if not a and not b:raise ValueError("at least one nonempty source is required")
    findings=[];matched=0
    for k in sorted(a.keys()|b.keys()):
        if k not in a:flags=["missing_source_a"]
        elif k not in b:flags=["missing_source_b"]
        else:
            ta,ca=a[k];tb,cb=b[k]
            flags=[]
            if abs(tb-ta)>limit:flags.append("timestamp_skew")
            if ca!=cb:flags.append("classification_mismatch")
        if flags:findings.append(dict(receipt=k,flags=flags))
        else:matched+=1
    return dict(schema="receipt-join/v1",matched=matched,held=len(findings),findings=findings)
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("batch",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().batch.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=correlate(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("ReceiptJoin: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
