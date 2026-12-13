# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""FunctionSentry offline AWS Lambda configuration policy."""
import argparse,csv,hashlib,json,re,sys
from collections import Counter
from datetime import date
from pathlib import Path

ATTR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX=24*1024*1024
ARN=re.compile(r"arn:aws(?:-[a-z0-9-]+)?:lambda:[a-z0-9-]+:[0-9]{12}:function:([A-Za-z0-9_-]{1,64})(?::([A-Za-z0-9_$-]{1,64}))?\Z",re.ASCII)
KMS=re.compile(r"arn:aws(?:-[a-z0-9-]+)?:kms:[a-z0-9-]+:[0-9]{12}:key/[A-Za-z0-9-]{8,64}\Z",re.ASCII)
VPC=re.compile(r"vpc-(?:[a-f0-9]{8}|[a-f0-9]{17})\Z",re.ASCII)
RUNTIME=re.compile(r"[a-z0-9][a-z0-9.-]{0,31}\Z",re.ASCII)
VERSION=re.compile(r"(?:[0-9]{1,19}|\$LATEST)\Z",re.ASCII)
OPTIONALS={"require_active_tracing","require_customer_kms","require_vpc","require_successful_update"}
POLICY_KEYS={"runtimes","allow_container_image","max_timeout_seconds","min_memory_mb"}|OPTIONALS
CSV_FIELDS=("function_arn","version","package_type","runtime","status","failed_checks","unknown_checks")

def uniq(items):
    out={}
    for k,v in items:
        if k in out:raise ValueError("Duplicate JSON member")
        out[k]=v
    return out

def loads(b):
    if len(b)>MAX:raise ValueError("Input exceeds 24 MiB")
    def fail(_):raise ValueError("Non-JSON numeric constant")
    return json.loads(b.decode("utf-8-sig"),object_pairs_hook=uniq,parse_constant=fail)

def day(s):
    if not isinstance(s,str) or not re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}",s):
        raise ValueError("Expected YYYY-MM-DD date")
    return date.fromisoformat(s)

def policy(b):
    p=loads(b)
    if (not isinstance(p,dict) or not set(p)<=POLICY_KEYS or not {"runtimes","allow_container_image","max_timeout_seconds","min_memory_mb"}<=set(p)):
        raise ValueError("Invalid policy fields")
    for key in {"allow_container_image"}|OPTIONALS:
        if key in p and type(p[key]) is not bool:raise ValueError(f"Expected Boolean {key}")
    if type(p["max_timeout_seconds"]) is not int or not 1<=p["max_timeout_seconds"]<=900:
        raise ValueError("max_timeout_seconds must be an integer from 1 to 900")
    if type(p["min_memory_mb"]) is not int or not 128<=p["min_memory_mb"]<=10240:
        raise ValueError("min_memory_mb must be an integer from 128 to 10240")
    table=p["runtimes"]
    if not isinstance(table,dict) or not 1<=len(table)<=100:
        raise ValueError("List 1–100 approved runtimes")
    for name,expiry in table.items():
        if not RUNTIME.fullmatch(name):raise ValueError("Invalid policy runtime")
        if expiry is not None:day(expiry)
    return p

def ingest(raw):
    obj=loads(raw)
    if not isinstance(obj,dict):raise ValueError("Expected a configuration or a ListFunctions object")
    if "Functions" in obj:
        fs=obj["Functions"]
        more=any(obj.get(k) not in (None,"") for k in ("NextMarker","NextToken"))
        if not isinstance(fs,list) or len(fs)>50000:
            raise ValueError("Functions must be a list of up to 50,000 configurations")
    else:
        fs=[obj];more=False
    indexed={}
    for f in fs:
        if not isinstance(f,dict):raise ValueError("Expected an object for each function")
        a=f.get("FunctionArn");v=f.get("Version")
        match=ARN.fullmatch(a) if isinstance(a,str) else None
        if match is None or not isinstance(v,str) or not VERSION.fullmatch(v):
            raise ValueError("Invalid Lambda ARN or version")
        q=match.group(2)
        if q is not None and q!=v:raise ValueError("ARN qualifier disagrees with Version")
        canonical=a.rsplit(":",1)[0] if q else a
        identity=canonical,v
        # Keep only reviewed fields. Input may include Environment.Variables, role ARNs and network details.
        row={
            "package":f.get("PackageType"),"runtime":f.get("Runtime"),"memory":f.get("MemorySize"),"timeout":f.get("Timeout"),
            "tracing":f.get("TracingConfig",{}).get("Mode") if isinstance(f.get("TracingConfig"),dict) else None,
            "kms_present":isinstance(f.get("KMSKeyArn"),str) and bool(KMS.fullmatch(f["KMSKeyArn"])),
            "vpc_present":isinstance(f.get("VpcConfig"),dict) and isinstance(f["VpcConfig"].get("VpcId"),str) and bool(VPC.fullmatch(f["VpcConfig"]["VpcId"])),
            "kms_reported":"KMSKeyArn" in f,"vpc_reported":"VpcConfig" in f,
            "update":f.get("LastUpdateStatus")}
        if identity in indexed and indexed[identity]!=row:
            raise ValueError("Conflicting exports for the same function and version")
        indexed[identity]=row
    return indexed,more

def inspect(a,v,r,p,when):
    checks={}
    def add(k,condition):
        checks[k]="unknown" if condition is None else "pass" if condition else "fail"
    package=r["package"] if r["package"] in ("Zip","Image") else None
    name=r["runtime"] if isinstance(r["runtime"],str) and RUNTIME.fullmatch(r["runtime"]) else None
    add("package_type_known",True if package else None)
    if package=="Zip":
        add("approved_runtime",name in p["runtimes"] if name else None)
        if name in p["runtimes"]:
            t=p["runtimes"][name]
            add("runtime_not_past_policy_date",when<=day(t) if t else True)
    if package=="Image":
        add("container_image_approved",p["allow_container_image"])
    add("minimum_memory",r["memory"]>=p["min_memory_mb"] if type(r["memory"]) is int and 128<=r["memory"]<=10240 else None)
    add("maximum_timeout",r["timeout"]<=p["max_timeout_seconds"] if type(r["timeout"]) is int and 1<=r["timeout"]<=900 else None)
    if p.get("require_active_tracing"):
        add("active_tracing",r["tracing"]=="Active" if r["tracing"] in ("Active","PassThrough") else None)
    if p.get("require_customer_kms"):
        add("customer_kms_configured",r["kms_present"] if r["kms_reported"] else None)
    if p.get("require_vpc"):
        add("vpc_declared",r["vpc_present"] if r["vpc_reported"] else None)
    if p.get("require_successful_update"):
        add("successful_update",r["update"]=="Successful" if r["update"] in ("Successful","Failed","InProgress") else None)
    failed=[k for k,s in checks.items() if s=="fail"];unknown=[k for k,s in checks.items() if s=="unknown"]
    return dict(function_arn=a,version=v,package_type=package,runtime=name,status="fail" if failed else "unknown" if unknown else "pass",
                failed_checks=failed,unknown_checks=unknown,checks=checks)

def analyze(src,pol,as_of):
    p=policy(pol);when=day(as_of);rows,more=ingest(src)
    fs=[inspect(a,v,r,p,when) for (a,v),r in sorted(rows.items())]
    s=Counter(x["status"] for x in fs)
    return dict(schema="nullify.function-sentry.v1",attribution=ATTR,as_of=as_of,
                source_sha256=hashlib.sha256(src).hexdigest(),policy_sha256=hashlib.sha256(pol).hexdigest(),
                export_has_continuation=more,functions=len(fs),
                states={k:s[k] for k in ("pass","fail","unknown")},rows=fs)

def read(f):
    with f.open("rb") as s:return s.read(MAX+1)

def main(argv=None):
    print(ATTR,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("export",type=Path);p.add_argument("policy",type=Path)
    p.add_argument("--as-of",required=True);p.add_argument("--format",choices=["json","csv"],default="json")
    a=p.parse_args(argv)
    try:r=analyze(read(a.export),read(a.policy),a.as_of)
    except (ValueError,OSError,RecursionError) as exc:p.exit(2,f"function-sentry: {exc}\n")
    if a.format=="json":print(json.dumps(r,indent=2,sort_keys=True,ensure_ascii=True))
    else:
        w=csv.DictWriter(sys.stdout,fieldnames=CSV_FIELDS,lineterminator="\n")
        w.writeheader()
        for row in r["rows"]:
            w.writerow({k:";".join(row[k]) if isinstance(row[k],list) else row[k] for k in CSV_FIELDS})
        print(json.dumps({k:v for k,v in r.items() if k!="rows"},sort_keys=True),file=sys.stderr)
    return int(not r["functions"] or r["export_has_continuation"] or r["states"]["fail"]>0 or r["states"]["unknown"]>0)

if __name__=="__main__":
    sys.exit(main())
