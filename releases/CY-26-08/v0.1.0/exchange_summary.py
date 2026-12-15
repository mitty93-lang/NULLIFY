# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Generate a fixed-window consortium summary without identifiers or event details."""
import argparse,hashlib,hmac,json,re,sys
from collections import defaultdict
from datetime import date,timedelta
from pathlib import Path
CATEGORIES={"recovery","unavailable","data_integrity","policy","configuration"}
def name(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}",x):raise ValueError("invalid opaque participant")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid UTC date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected input fields")
def aggregate(plan,e):
    shape(plan,"schema participants week threshold categories");shape(e,"schema week observations")
    if plan["schema"]!="nullify.exchange.policy/v1" or e["schema"]!="nullify.exchange.snapshot/v1":raise ValueError("unsupported schema")
    start=day(plan["week"]);end=start+timedelta(days=7);threshold=plan["threshold"]
    if start.weekday()!=0 or day(e["week"])!=start or type(threshold) is not int or not 3<=threshold<=1000:
        raise ValueError("invalid weekly window or threshold")
    ms=plan["participants"];cs=plan["categories"]
    if not isinstance(ms,list) or not threshold<=len(ms)<=10000 or not isinstance(cs,list) or not 1<=len(cs)<=len(CATEGORIES):
        raise ValueError("invalid participants or categories")
    members={name(x) for x in ms};categories={name(x) for x in cs}
    if len(members)!=len(ms) or len(categories)!=len(cs) or not categories<=CATEGORIES:raise ValueError("invalid participants or categories")
    seen=defaultdict(set); rows=e["observations"]
    if not isinstance(rows,list) or len(rows)>50000:raise ValueError("invalid observation count")
    for r in rows:
        shape(r,"participant category date");m=name(r["participant"]); c=name(r["category"]); d=day(r["date"])
        if m not in members or c not in categories or not start<=d<end:raise ValueError("observation outside approved scope")
        seen[c].add(m)
    # Do not emit suppressed counts, participant universe size, raw metadata, or grand totals.
    return dict(schema="nullify.exchange.aggregate/v1",week=start.isoformat(),categories=[dict(category=c,status="shared",participating_organizations=len(seen[c])) if len(seen[c])>=threshold else dict(category=c,status="suppressed") for c in sorted(categories)])
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize input")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    c=argparse.ArgumentParser(description=__doc__)
    for k in ("policy","snapshot"):c.add_argument(k,type=Path)
    c.add_argument("--policy-sha256",required=True);a=c.parse_args()
    try:
        b=read(a.policy)
        if not re.fullmatch(r"[a-f0-9]{64}",a.policy_sha256) or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),a.policy_sha256):raise ValueError("policy pin mismatch")
        report=aggregate(parse(b),parse(read(a.snapshot)))
    except (ValueError,OSError,RecursionError,TypeError,OverflowError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(report,sort_keys=True));return 0
if __name__=="__main__":sys.exit(main())
