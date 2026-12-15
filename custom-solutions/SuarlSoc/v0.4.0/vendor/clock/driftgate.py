#!/usr/bin/env python3
"""DriftGate offline affine clock fit for paired instrument timestamps."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import fmean, median
import sys

ATTR = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
HEADER = ["segment","observation_id","local_seconds","reference_seconds","uncertainty_seconds"]
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}",re.ASCII)
MAX_BYTES = 12 * 1024 * 1024
MAX_ROWS = 30000
MAX_SEGMENTS = 500
MAX_PAIRS_GRID = 129

def number(v):
    if not isinstance(v,str) or not 0<len(v)<=40:
        raise ValueError("invalid decimal timestamp")
    n = Decimal(v)
    if not n.is_finite() or abs(n)>Decimal("1e15") or n.as_tuple().exponent < -18:
        raise ValueError("decimal timestamp out of range")
    return n

def parse(path):
    with Path(path).open("rb") as io:
        raw=io.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("observation file exceeds 12 MiB")
    reader=csv.DictReader(raw.decode("utf-8-sig").splitlines(),strict=True)
    if reader.fieldnames!=HEADER:
        raise ValueError("expected exact documented CSV header")
    groups=defaultdict(list)
    seen=set()
    for i,row in enumerate(reader,2):
        if i>MAX_ROWS+1:
            raise ValueError("too many observations")
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f"row {i}: wrong field count")
        s,k=row["segment"],row["observation_id"]
        if not LABEL.fullmatch(s) or not LABEL.fullmatch(k) or (s,k) in seen:
            raise ValueError(f"row {i}: invalid or duplicate segment/observation identifier")
        try:
            local,ref,uncertainty=[number(row[c]) for c in HEADER[2:]]
        except (ValueError,InvalidOperation) as exc:
            raise ValueError(f"row {i}: {exc}") from exc
        if not 0<=uncertainty<=300:
            raise ValueError(f"row {i}: uncertainty outside 0 to 300 seconds")
        groups[s].append((local,k,ref,float(uncertainty)))
        if len(groups)>MAX_SEGMENTS:
            raise ValueError("too many segments; split the input")
        seen.add((s,k))
    if not groups:
        raise ValueError("no observations")
    return groups,hashlib.sha256(raw).hexdigest()

def pilot(xs,ys):
    n=len(xs)
    points=range(n) if n<=MAX_PAIRS_GRID else [(i*(n-1))//(MAX_PAIRS_GRID-1) for i in range(MAX_PAIRS_GRID)]
    points=list(points)
    slopes=[(ys[j]-ys[i])/(xs[j]-xs[i]) for pos,i in enumerate(points) for j in points[pos+1:]]
    m=median(slopes)
    return median(y-m*x for x,y in zip(xs,ys)),m

def affine(xs,ys):
    xx,yy=fmean(xs),fmean(ys)
    denom=math.fsum((x-xx)**2 for x in xs)
    if denom==0:
        raise ValueError("inlier times have zero variance")
    slope=math.fsum((x-xx)*(y-yy) for x,y in zip(xs,ys))/denom
    return yy-slope*xx,slope

def fit_segment(group,min_gate,max_ppm,max_fraction):
    rows=sorted(group)
    origin=rows[0][0]
    if len(rows)<5:
        return {"status":"review","reasons":["fewer_than_five_observations"],"observations":len(rows)}
    xs=[float(local-origin) for local,_,_,_ in rows]
    ys=[float(ref-local) for local,_,ref,_ in rows]
    if any(b<=a for a,b in zip(xs,xs[1:])):
        return {"status":"review","reasons":["nonincreasing_or_unresolved_local_timestamps"],"observations":len(rows)}
    if xs[-1]<1:
        return {"status":"review","reasons":["local_span_below_one_second"],"observations":len(rows)}
    p,q=pilot(xs,ys)
    deviations=[y-(p+q*x) for x,y in zip(xs,ys)]
    center=median(deviations)
    mad=median(abs(r-center) for r in deviations)
    guard=max(min_gate,4.4478*mad)
    thresholds=[max(guard,3*u) for _,_,_,u in rows]
    accepted=[i for i,(r,g) in enumerate(zip(deviations,thresholds)) if abs(r-center)<=g]
    kept=set(accepted)
    if len(accepted)<3:
        return {"status":"review","reasons":["too_few_inliers"],"observations":len(rows),"inliers":len(accepted)}
    t,s=affine([xs[i] for i in accepted],[ys[i] for i in accepted])
    offset_ppm=s*1e6
    residuals=[y-(t+s*x) for x,y in zip(xs,ys)]
    reasons=[]
    if len(accepted)/len(rows) < 1-max_fraction:
        reasons.append("outlier_fraction_exceeded")
    if abs(offset_ppm)>max_ppm:
        reasons.append("drift_magnitude_exceeded")
    if s<=-1:
        reasons.append("nonmonotonic_mapping")
    if any(abs(residuals[i])>thresholds[i] for i in accepted):
        reasons.append("refit_residual_exceeded_gate")
    rs=[residuals[i] for i in accepted]
    return {"status":"review" if reasons else "qualified",
            "reasons":reasons,"observations":len(rows),"inliers":len(kept),"local_span_seconds":xs[-1],
            "local_origin_seconds":str(origin),"offset_at_origin_seconds":t,"drift_ppm":offset_ppm,
            "inlier_rms_seconds":math.sqrt(fmean(r*r for r in rs)),
            "max_abs_inlier_residual_seconds":max(map(abs,rs)),
            "robust_gate_seconds":guard,
            "residuals":[{"id":row[1],"local_seconds":str(row[0]),"residual_seconds":residual,
                          "gate_seconds":thresholds[i],"pilot_inlier":i in kept}
                         for i,(row,residual) in enumerate(zip(rows,residuals))]}

def main(argv=None):
    print(ATTR,file=sys.stderr)
    p=ArgumentParser(description=__doc__)
    p.add_argument("observations")
    p.add_argument("--min-gate-seconds",type=float,default=.0001)
    p.add_argument("--maximum-absolute-ppm",type=float,default=1000)
    p.add_argument("--maximum-outlier-fraction",type=float,default=.25)
    p.add_argument("--require-qualified",action="store_true")
    a=p.parse_args(argv)
    try:
        if not (0<a.min_gate_seconds<=300 and 0<a.maximum_absolute_ppm<1e6 and 0<=a.maximum_outlier_fraction<.5):
            raise ValueError("invalid policy bounds")
        groups,digest=parse(a.observations)
        result={s:fit_segment(rows,a.min_gate_seconds,a.maximum_absolute_ppm,a.maximum_outlier_fraction)
                for s,rows in sorted(groups.items())}
        print(json.dumps({"schema":"driftgate.report.v1","input_sha256":digest,
                          "policy":{"min_gate_seconds":a.min_gate_seconds,
                                    "maximum_absolute_ppm":a.maximum_absolute_ppm,
                                    "maximum_outlier_fraction":a.maximum_outlier_fraction},
                          "segments":result},sort_keys=True,indent=2,allow_nan=False))
    except (OSError,ValueError,csv.Error,OverflowError) as e:
        p.exit(2,f"{e}\n")
    return 3 if a.require_qualified and any(r["status"]=="review" for r in result.values()) else 0

if __name__=="__main__":
    raise SystemExit(main())
