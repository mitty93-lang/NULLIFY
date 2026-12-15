# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare matched defensive benchmark outcomes without ingesting test payloads."""
import argparse,hashlib,hmac,json,math,re,sys
from fractions import Fraction
from pathlib import Path
def name(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected evidence keys")
def integer(x,n):
    if type(x) is not int or not 0<=x<=n:raise ValueError("invalid bound")
    return x
def index(rows,key,fields):
    if not isinstance(rows,list) or len(rows)>5000:raise ValueError("invalid row count")
    o={}
    for r in rows:
        shape(r,fields);k=name(r[key])
        if k in o:raise ValueError("duplicate benchmark row")
        o[k]=r
    return o
def check(p,r):
    shape(p,"schema benchmark baseline candidate alpha_ppm cohorts cases")
    shape(r,"schema benchmark baseline candidate results")
    if p["schema"]!="nullify.benchmark.policy/v1" or r["schema"]!="nullify.benchmark.results/v1":
        raise ValueError("unsupported benchmark schema")
    for k in ("benchmark","baseline","candidate"):
        if name(p[k])!=name(r[k]):raise ValueError("wrong benchmark or build")
    if p["baseline"]==p["candidate"]:raise ValueError("builds must differ")
    alpha=integer(p["alpha_ppm"],500000)
    if not alpha:raise ValueError("alpha must be positive")
    c=index(p["cohorts"],"cohort","cohort floor_percent minimum_cases")
    cases=index(p["cases"],"case","case cohort")
    actual=index(r["results"],"case","case baseline_pass candidate_pass")
    if not c or not cases or not actual.keys()<=cases.keys():raise ValueError("invalid case population")
    bins={k:dict(total=0,present=0,passed=0,regressions=0,improvements=0) for k in c}
    for k,x in cases.items():
        scope=name(x["cohort"])
        if scope not in bins:raise ValueError("unknown cohort")
        b=bins[scope];b["total"]+=1
        if k not in actual:continue
        q=actual[k];old,new=q["baseline_pass"],q["candidate_pass"]
        if type(old) is not bool or type(new) is not bool:raise ValueError("case outcomes must be Boolean")
        b["present"]+=1;b["passed"]+=new;b["regressions"]+=old and not new;b["improvements"]+=new and not old
    output=[]
    for k,b in sorted(bins.items()):
        requirement=c[k];floor=integer(requirement["floor_percent"],100);min_cases=integer(requirement["minimum_cases"],5000)
        if not min_cases:raise ValueError("minimum case count must be positive")
        held=[]
        if b["present"]<b["total"]:held.append("missing_cases")
        if b["present"]<min_cases:held.append("insufficient_cases")
        if b["present"] and 100*b["passed"]<floor*b["present"]:held.append("below_floor")
        n=b["regressions"]+b["improvements"]
        # Exact one-sided binomial test on discordant matched pairs (null equal change direction).
        if b["regressions"]>b["improvements"]:
            numerator=sum(math.comb(n,i) for i in range(b["improvements"]+1));denominator=2**n
        else:numerator,denominator=1,1
        prob=Fraction(numerator,denominator)
        if b["present"]==b["total"] and prob*1000000<=alpha:held.append("paired_regression_signal")
        output.append(dict(cohort=k,findings=held,one_sided_p=float(prob),**b))
    return dict(benchmark=p["benchmark"],ready=all(not x["findings"] for x in output),cohorts=output)
def pairs(items):
    d=dict(items)
    if len(d)!=len(items):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("policy",type=Path);p.add_argument("outcomes",type=Path);p.add_argument("--sha256",required=True);a=p.parse_args()
    try:
        raw=read(a.policy)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.sha256):raise ValueError("policy pin mismatch")
        r=check(parse(raw),parse(read(a.outcomes)))
    except (ValueError,OSError,TypeError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(not r["ready"])
if __name__=="__main__":sys.exit(main())
