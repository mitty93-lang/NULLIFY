# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Review exported DMARC records without DNS lookups or mail operations."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path
from urllib.parse import urlsplit

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_BYTES=16*1024*1024
MAX_ITEMS=20000
MAX_TXT=8192
POLICY={"none","quarantine","reject"}
VALUES={"p":POLICY,"np":POLICY,"sp":POLICY,"psd":{"y","n","u"},"t":{"y","n"},
        "adkim":{"r","s"},"aspf":{"r","s"}}
HISTORIC={"pct","ri","rf"}
STANDARD=VALUES.keys() | {"v","rua","ruf","fo"}
ROW_ID=re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:-]{0,127}",re.ASCII)
TAG=re.compile(r"[A-Za-z]{1,64}",re.ASCII)
URI=re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:[A-Za-z0-9._~:/?#[\]@\$&'()*+=;%\-]*",re.ASCII)
DOMAIN=re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?",re.ASCII)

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
        blob=f.read(MAX_BYTES+1)
    if len(blob)>MAX_BYTES:
        raise ValueError("input exceeds 16 MiB")
    return blob,hashlib.sha256(blob).hexdigest()

def txt(item):
    if type(item) is list and 1<=len(item)<=128 and all(type(x) is str and len(x.encode("utf-8"))<=255 for x in item):
        item="".join(item)
    if type(item) is not str or len(item.encode("utf-8"))>MAX_TXT:
        raise ValueError("invalid or oversized TXT record")
    if any(ord(c)<32 and c!="\t" or ord(c)>126 for c in item):
        raise ValueError("TXT record must use printable ASCII and optional tabs")
    return item

def tag(part):
    k,sep,v=part.partition("=")
    k,v=k.strip().lower(),v.strip()
    return (k,v) if sep and TAG.fullmatch(k) and v else (None,None)

def report_destinations(raw):
    known=bad=old=0
    for token in raw.split(","):
        uri=token.strip()
        removed=re.search(r"![0-9]+[kmgt]?$",uri)
        if removed is not None:
            uri=uri[:removed.start()]
            old+=1
        if not URI.fullmatch(uri) or re.search(r"%(?![0-9a-fA-F]{2})",uri):
            bad+=1
            continue
        try:
            p=urlsplit(uri)
            if p.scheme=="mailto":
                mailbox=p.path
                local,sep,domain=mailbox.rpartition("@")
                if (p.netloc or not sep or not local or "@" in local or
                    not DOMAIN.fullmatch(domain) or ".." in domain):
                    raise ValueError
            elif p.scheme in ("http","https") and not p.hostname:
                raise ValueError
            elif not p.path and not p.netloc:
                raise ValueError
            known+=1
        except ValueError:
            bad+=1
    return {"valid_uri_shapes":known,"invalid_uri_shapes":bad,"historic_size_suffixes":old}

def assess(records):
    if type(records) is not list or len(records)>64:
        raise ValueError("txt_records must be a list of at most 64 records")
    matching=[]
    misplaced_version=False
    for record in records:
        parts=txt(record).split(";")
        if tag(parts[0])==("v","DMARC1"):
            matching.append(parts)
        elif any(tag(p)[0]=="v" for p in parts):
            misplaced_version=True
    out={"input_records":len(records),"dmarc_candidate_records":len(matching),
         "issues":[],"policy":None,"reporting":{}}
    issues=out["issues"]
    if len(matching)!=1:
        issues.append("multiple_dmarc_records_discarded" if matching else
                      "version_missing_misplaced_or_invalid" if misplaced_version else "no_dmarc_record")
        return out
    parts=matching[0]
    if len(parts)>1 and parts[-1].strip()=="":
        parts=parts[:-1]
    tags={}
    for pos,part in enumerate(parts,1):
        key,value=tag(part)
        if key is None:
            issues.append(f"malformed_tag_at_{pos}")
        elif key in tags:
            issues.append(f"duplicate_tag:{key}")
        else:
            tags[key]=value
    invalid=set()
    for key,value in tags.items():
        if key in VALUES and value.lower() not in VALUES[key]:
            issues.append(f"invalid_value:{key}"); invalid.add(key)
        elif key=="fo":
            terms=value.lower().split(":")
            codes=set(terms)
            if len(terms)!=len(codes) or not codes <= {"0","1","d","s"} or {"0","1"} <= codes:
                issues.append("invalid_value:fo")
        elif key in ("rua","ruf"):
            stats=report_destinations(value)
            out["reporting"][key]=stats
            if stats["invalid_uri_shapes"]:
                issues.append(f"invalid_reporting_uri:{key}")
            if stats["historic_size_suffixes"]:
                issues.append(f"historic_reporting_size_suffix:{key}")
        elif key in HISTORIC:
            issues.append(f"historic_tag:{key}")
        elif key not in STANDARD:
            issues.append(f"unknown_tag:{key}")
    if "p" not in tags:
        issues.append("recommended_p_tag_missing")
    elif tags["p"].lower()=="none":
        issues.append("no_enforcement_requested")
    if tags.get("t","n").lower()=="y":
        issues.append("test_mode_requested")
    if any(k.startswith(("duplicate_tag:","malformed_tag_at_")) for k in issues):
        # Keep structural syntax problems visible rather than guessing receiver behavior.
        return out
    condition="declared_valid_policy"
    if "p" not in tags or invalid & {"p","sp","np"}:
        if out["reporting"].get("rua",{}).get("valid_uri_shapes",0):
            condition="rfc9989_aggregate_reporting_fallback"
            p=sp=np="none"
        else:
            out["policy"]={"condition":"no_processing_in_invalid_policy_branch"}
            return out
    else:
        p=tags["p"].lower()
        sp=tags.get("sp",p).lower()
        np=tags.get("np",sp).lower()
    testing=tags.get("t","n").lower()=="y"
    lower={"none":"none","quarantine":"none","reject":"quarantine"}
    out["policy"]={"condition":condition,"test_mode":testing,
                   "queried_domain_declared":p,"existing_subdomain_if_org_policy":sp,
                   "nonexistent_subdomain_if_org_policy":np,
                   "queried_domain_test_mode_preference":lower[p] if testing else p,
                   "existing_subdomain_test_mode_preference":lower[sp] if testing else sp,
                   "nonexistent_subdomain_test_mode_preference":lower[np] if testing else np,
                   "dkim_alignment":tags.get("adkim","r").lower() if "adkim" not in invalid else "r",
                   "spf_alignment":tags.get("aspf","r").lower() if "aspf" not in invalid else "r"}
    return out

def inventory(doc):
    if type(doc) is not dict or set(doc)!={"policies"} or type(doc["policies"]) is not list or not 1<=len(doc["policies"])<=MAX_ITEMS:
        raise ValueError("expected a nonempty policies array (up to 20000)")
    results={}
    for item in doc["policies"]:
        if type(item) is not dict or set(item)!={"id","txt_records"}:
            raise ValueError("each policy requires id and txt_records")
        key=item["id"]
        if type(key) is not str or not ROW_ID.fullmatch(key) or key in results:
            raise ValueError("invalid or duplicate policy identifier")
        results[key]=assess(item["txt_records"])
    return [{"id":key,**results[key]} for key in sorted(results)]

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    parser=argparse.ArgumentParser(description=__doc__)
    p=parser.add_mutually_exclusive_group(required=True)
    p.add_argument("--inventory")
    p.add_argument("--txt")
    parser.add_argument("--require-clear",action="store_true")
    a=parser.parse_args(argv)
    try:
        raw,digest=read(a.inventory or a.txt)
        if a.inventory:
            source=json.loads(raw,object_pairs_hook=unique)
        else:
            text=raw.decode("utf-8-sig").strip("\r\n")
            source={"policies":[{"id":"local","txt_records":[text]}]}
        items=inventory(source)
        count=sum(bool(x["issues"]) for x in items)
        print(json.dumps({"schema":"mailpolicy-lens.rfc9989.v1","input_sha256":digest,
                          "counts":{"policies":len(items),"review":count},"policies":items},
                         sort_keys=True,indent=2))
    except (OSError,TypeError,ValueError,RecursionError) as exc:
        parser.exit(2,f"{exc}\n")
    return 3 if a.require_clear and count else 0

if __name__=="__main__":
    raise SystemExit(main())
