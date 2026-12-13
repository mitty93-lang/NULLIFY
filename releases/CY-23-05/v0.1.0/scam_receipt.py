# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Create a minimized local scam report receipt without opening any links."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

CREDIT=("NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
        "https://github.com/mitty93-lang/NULLIFY")
LIMIT=2*1024*1024
TOKEN=re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}",re.ASCII)
DNS=re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",re.ASCII)
HEX=re.compile(r"[A-Fa-f0-9]{64}",re.ASCII)
DATE=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",re.ASCII)
CHANNELS={"email","sms","messaging","social"}
CATEGORIES={"payment_request","credential_request","impersonation_reported","unexpected_link","unexpected_attachment","other"}
OUTCOMES={"received_only","interaction_reported","loss_reported","unknown"}


def exact(x,keys):
    if not isinstance(x,dict) or x.keys()!=keys:raise ValueError("unexpected or missing fields")


def enum(v,allowed):
    if not isinstance(v,str) or v not in allowed:raise ValueError("unsupported enumerated value")
    return v


def domain(link):
    if (not isinstance(link,str) or len(link)>2048 or
            any(c.isspace() or ord(c)<32 or ord(c)==127 for c in link) or chr(92) in link):
        raise ValueError("invalid supplied link format")
    u=urlsplit(link)
    if (u.scheme not in {"http","https"} or not u.hostname or
            u.username is not None or u.password is not None or u.port not in (None,80,443)):
        raise ValueError("link needs a standard HTTP(S) DNS origin without user info")
    h=u.hostname.removesuffix(".").encode("idna").decode("ascii").lower()
    try:ipaddress.ip_address(h)
    except ValueError:pass
    else:raise ValueError("literal IP addresses are not accepted")
    parts=h.split(".")
    if len(h)>253 or len(parts)<2 or parts[-1].isdigit() or any(not DNS.fullmatch(p) for p in parts):
        raise ValueError("invalid DNS hostname")
    return h.replace(".","[.]")


def report(doc, include_domains=False):
    exact(doc,{"schema","records"})
    if doc["schema"]!="nullify.scam-observations.v1" or not isinstance(doc["records"],list) or not 1<=len(doc["records"])<=2000:
        raise ValueError("expected 1 to 2,000 structured observations")
    rows=[]
    ids=set()
    counts=Counter()
    for n,r in enumerate(doc["records"],1):
        try:
            exact(r,{"id","received","channel","categories","outcome","links","evidence_sha256"})
            k=r["id"]; v=r["received"]; e=r["evidence_sha256"]
            if not isinstance(k,str) or not TOKEN.fullmatch(k) or k in ids:
                raise ValueError("invalid or repeated report ID")
            if not isinstance(v,str) or not DATE.fullmatch(v):
                raise ValueError("expected a calendar date")
            v=date.fromisoformat(v).isoformat()
            if not isinstance(e,str) or not HEX.fullmatch(e):
                raise ValueError("expected a SHA-256 digest supplied by the reporter")
            channel=enum(r["channel"],CHANNELS); outcome=enum(r["outcome"],OUTCOMES)
            c=r["categories"]; links=r["links"]
            if not isinstance(c,list) or not 1<=len(c)<=6 or not isinstance(links,list) or len(links)>16:
                raise ValueError("expected 1 to 6 categories and at most 16 links")
            categories=sorted({enum(x,CATEGORIES) for x in c})
            domains=sorted({domain(link) for link in links})
            record=dict(id=k,received=v,channel=channel,declared_categories=categories,
                        declared_outcome=outcome,distinct_link_hosts=len(domains),evidence_sha256=e.lower())
            if include_domains:record["defanged_hosts"]=domains
            rows.append(record); counts[channel]+=1; ids.add(k)
        except ValueError as exc:
            raise ValueError(f"observation {n}: invalid record") from None
    return {"schema":"nullify.scam-receipt.v1","observations":sorted(rows,key=lambda x:(x["received"],x["id"])),
            "counts_by_channel":dict(sorted(counts.items()))}


def unique(items):
    out={}
    for k,v in items:
        if k in out:raise ValueError("duplicate JSON key")
        out[k]=v
    return out


def read(p):
    if not p.is_file():raise ValueError("expected a regular input file")
    with p.open("rb") as f:b=f.read(LIMIT+1)
    if len(b)>LIMIT:raise ValueError("input exceeds 2 MiB")
    return json.loads(b.decode("utf-8"),object_pairs_hook=unique),hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("input",type=Path)
    p.add_argument("--include-domains",action="store_true",help="include defanged DNS hostnames in the output")
    a=p.parse_args()
    try:
        d,h=read(a.input);out=report(d,a.include_domains);out["input_sha256"]=h
    except (ValueError,OSError,RecursionError):
        print("NULLIFY: invalid export; check the documented input schema and file limits",file=sys.stderr)
        return 2
    print(CREDIT,file=sys.stderr);print(json.dumps(out,indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
