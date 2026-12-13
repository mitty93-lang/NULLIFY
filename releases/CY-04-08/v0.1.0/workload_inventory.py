# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Inventory Kubernetes service-account settings without contacting a cluster."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX = 16 * 1024 * 1024
NAME = re.compile(r"[a-z0-9](?:[a-z0-9.-]{0,251}[a-z0-9])?", re.ASCII)

def fail(message):
    raise ValueError(message)

def pairs(items):
    answer = {}
    for k, v in items:
        if k in answer:
            fail("duplicate JSON key")
        answer[k] = v
    return answer

def read(path):
    p = Path(path)
    if not stat.S_ISREG(p.lstat().st_mode):
        fail("expected regular input file")
    f = os.open(p, os.O_RDONLY | getattr(os,"O_NOFOLLOW",0)
                | getattr(os,"O_NONBLOCK",0) | getattr(os,"O_BINARY",0))
    with os.fdopen(f,"rb") as src:
        if not stat.S_ISREG(os.fstat(src.fileno()).st_mode):
            fail("expected regular input file")
        data = src.read(MAX + 1)
    if len(data) > MAX:
        fail("input exceeds 16 MiB")
    return json.loads(data,object_pairs_hook=pairs), hashlib.sha256(data).hexdigest()

def obj(value):
    if type(value) is not dict:
        fail("expected JSON object")
    return value

def array(value):
    if type(value) is not list or len(value) > 50000:
        fail("expected a list with at most 50,000 entries")
    return value

def name(value):
    if type(value) is not str or not NAME.fullmatch(value):
        fail("invalid Kubernetes name")
    return value

def mount(record):
    setting = record.get("automountServiceAccountToken")
    if setting is not None and type(setting) is not bool:
        fail("automountServiceAccountToken must be a Boolean or null")
    return setting

def location(record):
    meta = obj(record["metadata"])
    return name(meta.get("namespace","default")), name(meta["name"])

def native(record, wanted, singular):
    if (obj(record).get("apiVersion"), record.get("kind")) != ("v1", wanted):
        fail(f"expected core/v1 {wanted}")
    page = obj(record.get("metadata", {}))
    if page.get("continue") or page.get("remainingItemCount"):
        fail(f"incomplete paginated {wanted}; export all pages")
    for item in array(record["items"]):
        if obj(item).get("kind", singular) != singular or item.get("apiVersion","v1") != "v1":
            fail(f"unexpected object in {wanted}")
        yield item

def audience(value):
    if type(value) is not str or not 0 < len(value) <= 2048 or any(not c.isprintable() or c.isspace() for c in value):
        fail("invalid projected token audience")
    return value

def policy_index(record):
    if set(obj(record)) != {"bindings"}:
        fail("expected bindings array")
    index = {}
    for binding in array(record["bindings"]):
        if set(obj(binding)) != {"namespace","service_account","owner","allow_automount","allowed_audiences"}:
            fail("unexpected policy binding fields")
        key = name(binding["namespace"]),name(binding["service_account"])
        owner = binding["owner"]
        if (key in index or type(binding["allow_automount"]) is not bool or type(owner) is not str
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:@/-]{0,127}",owner,re.ASCII)):
            fail("duplicate binding or invalid policy owner or automount setting")
        raw = array(binding["allowed_audiences"])
        audiences = set(map(audience, raw))
        if len(raw)!=len(audiences):
            fail("duplicate allowed audience")
        index[key] = (owner,binding["allow_automount"],audiences)
    return index

def projections(spec, allowed):
    tokens = []
    for volume in array(spec.get("volumes",[])):
        volume = obj(volume)
        if "projected" not in volume:
            continue
        sources = array(obj(volume["projected"])["sources"])
        vname = name(volume["name"])
        customary = (vname.startswith("kube-api-access-") and len(sources)==3
                     and {key for source in sources for key in obj(source)} ==
                     {"serviceAccountToken","configMap","downwardAPI"})
        for source in sources:
            if "serviceAccountToken" not in obj(source):
                continue
            token = obj(source["serviceAccountToken"])
            explicit = token.get("audience")
            if explicit not in (None,""):
                explicit = audience(explicit)
            else:
                explicit = None
            expiration = token.get("expirationSeconds")
            if expiration is not None and (type(expiration) is not int or not 600 <= expiration < 2**32):
                fail("invalid projected token expiration")
            tokens.append({"volume":vname,"audience":explicit,"standard_mount_shape":customary,
                           "declared_expiration_seconds":expiration,
                           "audience_status":("implicit_server_default" if explicit is None else
                                              "no_binding_policy" if allowed is None else
                                              "allowed" if explicit in allowed else "outside_allowed_audiences")})
    return tokens

def inventory(pods, accounts, policy):
    indexed = {}
    policies = policy_index(policy)
    for acc in native(accounts,"ServiceAccountList","ServiceAccount"):
        key=location(acc)
        if key in indexed:
            fail("duplicate ServiceAccount")
        indexed[key]=mount(acc)
    rows = {}
    counts = {"pods":0,"review":0,"accounts":len(indexed),"projected_token_sources":0}
    for pod in native(pods,"PodList","Pod"):
        ns, pod_name = location(pod)
        pid = ns,pod_name
        if pid in rows:
            fail("duplicate Pod")
        spec = obj(pod["spec"])
        effective_sa = spec.get("serviceAccountName")
        alias = spec.get("serviceAccount")
        if effective_sa and alias and effective_sa!=alias:
            fail("conflicting service account name fields")
        sa = name(effective_sa or alias or "default")
        key = ns,sa
        pod_override, account_override = mount(spec), indexed.get(key)
        if pod_override is not None:
            effective, origin = pod_override,"pod"
        elif account_override is not None:
            effective, origin = account_override,"service_account"
        elif key in indexed:
            effective, origin = True,"kubernetes_default"
        else:
            effective, origin = None,"account_missing"
        binding = policies.get(key)
        tokens = projections(spec,binding[2] if binding else None)
        issues = []
        if key not in indexed:
            issues.append("service_account_not_in_export")
        if not binding:
            issues.append("no_owner_binding")
        elif effective is True and not binding[1]:
            issues.append("automatic_mount_not_allowed")
        if sa=="default" and effective is True:
            issues.append("default_account_automatic_mount")
        if any(t["audience_status"]=="outside_allowed_audiences" for t in tokens):
            issues.append("projected_audience_not_allowed")
        if any(t["audience_status"]=="implicit_server_default" and
               (not t["standard_mount_shape"] or effective is not True) for t in tokens):
            issues.append("projected_audience_not_declared")
        counts["pods"]+=1
        counts["review"]+=bool(issues)
        counts["projected_token_sources"]+=len(tokens)
        rows[pid]={"namespace":ns,"pod":pod_name,"service_account":sa,
                   "owner":binding[0] if binding else None,"automount_configured":effective,
                   "automount_source":origin,"issues":issues,"projections":tokens}
    return {"schema_version":1,"counts":counts,"pods":[rows[k] for k in sorted(rows)]}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pods")
    p.add_argument("accounts")
    p.add_argument("policy")
    p.add_argument("--format",choices=("json","csv"),default="json")
    p.add_argument("--require-clear",action="store_true")
    args=p.parse_args(argv)
    try:
        loaded=[read(f) for f in (args.pods,args.accounts,args.policy)]
        result=inventory(*(d for d,h in loaded))
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
        p.exit(2,f"invalid inventory: {exc}\n")
    if args.format=="json":
        result["input_sha256"]=dict(zip(("pods","accounts","policy"),(h for d,h in loaded)))
        print(json.dumps(result,sort_keys=True,indent=2))
    else:
        cols=("namespace","pod","service_account","owner","automount_configured","automount_source","issues")
        writer=csv.DictWriter(sys.stdout,fieldnames=cols,lineterminator="\n",extrasaction="ignore")
        writer.writeheader()
        for row in result["pods"]:
            if row["issues"]:
                writer.writerow({**row,"issues":";".join(row["issues"])})
    return 3 if args.require_clear and result["counts"]["review"] else 0

if __name__=="__main__":
    raise SystemExit(main())
