# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Generate security-header directives and check local HTTP response captures."""
import argparse,json,re,sys
from pathlib import Path

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
REFERRERS={"no-referrer","same-origin","strict-origin","strict-origin-when-cross-origin"}
FRAME={"DENY","SAMEORIGIN"}
TOKEN=re.compile(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+")
STATIC_CSP="default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors "


def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError("duplicate field: "+k)
        result[k]=v
    return result


def read(path):
    if not path.is_file() or path.stat().st_size>2*1024*1024:raise ValueError("expected a regular JSON file up to 2 MiB")
    return json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=unique)


def headers(p):
    fields={"schema","referrer","frame","static_csp","deny_device_features","hsts"}
    if not isinstance(p,dict) or set(p)-fields or p.get("schema")!="nullify.http-header-policy.v1":
        raise ValueError("invalid policy schema or unexpected field")
    ref=p.get("referrer","strict-origin-when-cross-origin");frame=p.get("frame","DENY")
    if not isinstance(ref,str) or ref not in REFERRERS or not isinstance(frame,str) or frame not in FRAME:
        raise ValueError("unsupported referrer or frame policy")
    x={"X-Content-Type-Options":"nosniff","Referrer-Policy":ref,"X-Frame-Options":frame}
    for field in ("static_csp","deny_device_features"):
        if type(p.get(field,False)) is not bool:raise ValueError(field+" must be boolean")
    if p.get("static_csp",False):
        x["Content-Security-Policy"]=STATIC_CSP+("'none'" if frame=="DENY" else "'self'")
    if p.get("deny_device_features",False):
        x["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
    if "hsts" in p:
        h=p["hsts"]
        if not isinstance(h,dict) or set(h)!={"max_age","include_subdomains"}:
            raise ValueError("hsts requires max_age and include_subdomains")
        age=h["max_age"]
        if type(age) is not int or not 1<=age<=63072000 or type(h["include_subdomains"]) is not bool:
            raise ValueError("invalid HSTS age or include_subdomains")
        x["Strict-Transport-Security"]=f"max-age={age}"+("; includeSubDomains" if h["include_subdomains"] else "")
    return x


def render_nginx(expected):
    return "".join(f'add_header {key} "{value}" always;\n' for key,value in expected.items())


def compare(expected,doc):
    if not isinstance(doc,dict) or not isinstance(doc.get("responses"),list) or not doc["responses"]:
        raise ValueError("expected a nonempty responses array")
    results=[]; seen=set()
    for r in doc["responses"]:
        if not isinstance(r,dict) or not isinstance(r.get("id"),str) or not r["id"].strip() or r["id"] in seen:
            raise ValueError("invalid or duplicate response ID")
        ident=r["id"];seen.add(ident)
        scheme=r.get("scheme")
        if scheme not in ("http","https") or not isinstance(r.get("headers"),list):
            raise ValueError("response requires http or https scheme and a headers array")
        observed={}
        for h in r["headers"]:
            if not isinstance(h,list) or len(h)!=2 or not all(isinstance(v,str) for v in h):
                raise ValueError("headers must be [name, value] pairs")
            name,value=h
            if not TOKEN.fullmatch(name) or any(ord(c)<32 and c!="\t" or ord(c)==127 for c in value):
                raise ValueError("invalid response header characters")
            observed.setdefault(name.lower(),[]).append(value.strip(" \t"))
        findings=[]
        for k,v in expected.items():
            vals=observed.get(k.lower(),[])
            if k=="Strict-Transport-Security" and scheme=="http":
                if vals:findings.append({"header":k,"issue":"hsts_on_http"})
                continue
            if not vals:findings.append({"header":k,"issue":"missing"})
            elif len(vals)!=1:findings.append({"header":k,"issue":"duplicate"})
            elif vals[0]!=v:findings.append({"header":k,"issue":"different"})
        results.append({"id":ident,"findings":findings})
    return {"passed":all(not r["findings"] for r in results),"responses":results}


def main():
    print(CREDIT,file=sys.stderr);p=argparse.ArgumentParser(description=__doc__)
    subs=p.add_subparsers(dest="action",required=True)
    gen=subs.add_parser("generate");gen.add_argument("policy",type=Path)
    gen.add_argument("--https-server",action="store_true",help="required when generating HSTS directives")
    chk=subs.add_parser("check");chk.add_argument("policy",type=Path);chk.add_argument("capture",type=Path)
    a=p.parse_args()
    try:
        expect=headers(read(a.policy))
        if a.action=="generate":
            if "Strict-Transport-Security" in expect and not a.https_server:
                raise ValueError("HSTS generation requires --https-server")
            print(render_nginx(expect),end="");return 0
        result=compare(expect,read(a.capture))
    except (OSError,ValueError,RecursionError) as e:
        print(f"header policy error: {e}",file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return 0 if result["passed"] else 1


if __name__=="__main__":
    sys.exit(main())
