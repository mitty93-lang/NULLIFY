# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Gate detection quality using paired, labeled offline alert outcomes."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def identifier(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid reference")
    return x
def integer(x,start,end):
    if type(x) is not int or not start<=x<=end:raise ValueError("invalid threshold")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def review(x):
    fields(x,"baseline proposal minimum_precision_bp minimum_recall_bp max_lost cases")
    b,p=identifier(x["baseline"]),identifier(x["proposal"])
    if b==p:raise ValueError("versions must differ")
    prec=integer(x["minimum_precision_bp"],1,10000)
    rec=integer(x["minimum_recall_bp"],1,10000)
    cap=integer(x["max_lost"],0,100000)
    if not isinstance(x["cases"],list) or not 1<=len(x["cases"])<=100000:raise ValueError("invalid case count")
    seen=set();positive=negative=tp=fp=old_tp=old_fp=lost=0
    for r in x["cases"]:
        fields(r,"id expected old proposed")
        k=identifier(r["id"])
        if k in seen:raise ValueError("duplicate case")
        seen.add(k)
        if any(type(r[q]) is not bool for q in ("expected","old","proposed")):raise ValueError("expected booleans")
        if r["expected"]:
            positive+=1;tp+=r["proposed"];old_tp+=r["old"];lost+=r["old"] and not r["proposed"]
        else:negative+=1;fp+=r["proposed"];old_fp+=r["old"]
    if not positive or not negative:raise ValueError("both label classes required")
    flags=[]
    if (tp+fp)==0 or tp*10000<prec*(tp+fp):flags.append("precision")
    if tp*10000<rec*positive:flags.append("recall")
    if lost>cap:flags.append("paired_regression")
    return {"schema":"score-guard/v1","versions":[b,p],"positive":positive,"negative":negative,
            "baseline":{"tp":old_tp,"fp":old_fp},"proposed":{"tp":tp,"fp":fp},"previous_positives_lost":lost,
            "accepted":not flags,"holds":flags}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("evidence",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().evidence.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(not o["accepted"])
    except (ValueError,OSError,RecursionError) as e:print("ScoreGuard: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
