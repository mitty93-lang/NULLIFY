# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Verify saved procurement control attestations against exact buyer dispositions."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def field(s,p,m):
    if not isinstance(s,str) or not re.fullmatch(p,s):raise ValueError(m)
    return s
def day(s):return date.fromisoformat(field(s,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def token(s):return field(s,r"[a-zA-Z0-9_.:-]{1,80}","invalid opaque identifier")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(rows,fields):
    if not isinstance(rows,list) or len(rows)>20000:raise ValueError("expected bounded records")
    out={}
    for r in rows:
        shape(r,fields); k=token(r["control"])
        if k in out:raise ValueError("duplicate control")
        out[k]=r
    return out
def audit(x):
    shape(x,"as_of bid revision requirements supplier acceptance")
    now=day(x["as_of"]); ident=(token(x["bid"]),token(x["revision"]))
    rules=index(x["requirements"],"control critical max_age_days")
    submissions=index(x["supplier"],"control bid revision submission date")
    decisions=index(x["acceptance"],"control bid revision submission reviewer decision date")
    if not rules or not set(submissions)<=set(rules) or not set(decisions)<=set(rules):
        raise ValueError("missing policy or unknown evidence control")
    for r in rules.values():
        if type(r["critical"]) is not bool or type(r["max_age_days"]) is not int or not 0<=r["max_age_days"]<=3650:
            raise ValueError("invalid requirement")
    for table in (submissions,decisions):
        for r in table.values():
            for key in ("bid","revision","submission"):token(r[key])
            if day(r["date"])>now:raise ValueError("future evidence")
            if table is decisions:
                token(r["reviewer"])
                if r["decision"] not in ("accepted","rejected","deferred"):raise ValueError("invalid disposition")
    result=[]; blocked=warning=0
    for k,rule in sorted(rules.items()):
        s=submissions.get(k); a=decisions.get(k); findings=[]
        if not s:findings.append("missing_submission")
        else:
            if (s["bid"],s["revision"])!=ident:findings.append("submission_wrong_bid_revision")
            if (now-day(s["date"])).days>rule["max_age_days"]:findings.append("stale_submission")
        if not a:findings.append("missing_buyer_review")
        else:
            if (a["bid"],a["revision"])!=ident:findings.append("review_wrong_bid_revision")
            if not s or a["submission"]!=s["submission"]:findings.append("review_wrong_submission")
            if s and day(a["date"])<day(s["date"]):findings.append("review_before_submission")
            if a["decision"]!="accepted":findings.append("review_"+a["decision"])
        result.append(dict(control=k,mandatory=rule["critical"],findings=findings))
        if findings:
            if rule["critical"]:blocked+=1
            else:warning+=1
    return dict(bid=ident[0],revision=ident[1],blocked=blocked,advisory_gaps=warning,results=result)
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
    print(json.dumps(r,sort_keys=True));return int(bool(r["blocked"]))
if __name__=="__main__":sys.exit(main())
