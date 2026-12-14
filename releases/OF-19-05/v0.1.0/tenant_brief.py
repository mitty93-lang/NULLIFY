"""Prepare tenant-specific and thresholded fleet reports from approved count records."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys

AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
PERIOD=re.compile(r"\d{4}-\d{2}")
LIMIT=8*1024*1024
FIELDS={"tenant","open","new","closed","escalated","overdue"}
COUNT=("open","new","closed","escalated","overdue")

def distinct_fields(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError("repeated JSON field")
        result[k]=v
    return result

def parse(obj):
    if not isinstance(obj,dict) or set(obj)!={"period","tenants"}:
        raise ValueError("expected period and tenants only")
    period=obj["period"]
    if not isinstance(period,str) or not PERIOD.fullmatch(period):
        raise ValueError("period must be YYYY-MM")
    dt.date.fromisoformat(period+"-01")
    tenants=obj["tenants"]
    if not isinstance(tenants,list) or not 1<=len(tenants)<=25000:
        raise ValueError("expected 1 to 25000 tenant rows")
    rows={}
    for item in tenants:
        if not isinstance(item,dict) or set(item)!=FIELDS:
            raise ValueError("invalid tenant row fields")
        tenant=item["tenant"]
        if not isinstance(tenant,str) or not ID.fullmatch(tenant):
            raise ValueError("invalid tenant identifier")
        canonical=tenant.casefold()
        if canonical in rows:
            raise ValueError("duplicate tenant identifier")
        c={k:item[k] for k in COUNT}
        if any(type(x) is not int or not 0<=x<=10**9 for x in c.values()):
            raise ValueError("counts must be nonnegative integers at most 1 billion")
        if c["overdue"]>c["open"]:
            raise ValueError("overdue exceeds open")
        rows[canonical]=(tenant,c)
    return period, rows

def report(period,rows,args):
    if args.tenant is not None:
        if not ID.fullmatch(args.tenant):
            raise ValueError("invalid tenant selector")
        matching=rows.get(args.tenant.casefold())
        if matching is None:
            raise ValueError("tenant not found")
        tenant,counts=matching
        return {"schema":"tenant-brief/tenant/v1","period":period,"tenant":tenant,
                "counts":counts,"review_queue":"priority" if counts["escalated"] or counts["overdue"] else "routine"}
    if len(rows)<args.min_tenants:
        return {"schema":"tenant-brief/fleet/v1","period":period,"status":"suppressed",
                "minimum_tenants":args.min_tenants}
    counts={k:sum(r[1][k] for r in rows.values()) for k in COUNT}
    return {"schema":"tenant-brief/fleet/v1","period":period,"status":"aggregate",
            "tenant_count":len(rows),"counts":counts}

def main():
    ap=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    ap.add_argument("file",type=Path)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--tenant")
    mode.add_argument("--fleet",action="store_true")
    ap.add_argument("--min-tenants",type=int,default=5)
    a=ap.parse_args()
    if not 3<=a.min_tenants<=25000:
        ap.error("--min-tenants must be between 3 and 25000")
    try:
        with a.file.open("rb") as stream:
            raw=stream.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("input exceeds 8 MiB")
        p,r=parse(json.loads(raw.decode("utf-8"),object_pairs_hook=distinct_fields))
        out=report(p,r,a)
    except (OSError,ValueError,RecursionError) as exc:
        print("TenantBrief: "+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(out,indent=2,sort_keys=True))
    return int(out.get("status")=="suppressed")

if __name__=="__main__":
    sys.exit(main())
