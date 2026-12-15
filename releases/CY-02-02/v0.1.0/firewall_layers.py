# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile effective Windows firewall profile evidence with saved policy layers."""
import argparse,json,sys
from datetime import timedelta
from pathlib import Path
import runpy
_core=runpy.run_path(str(Path(__file__).resolve().with_name("endpoint.py")))
opaque,read,report,shape,stamp=(_core[k] for k in ("opaque","read","report","shape","stamp"))

def layer_check(layer,capture,as_of,verified):
    shape(layer,"schema host capture views")
    if layer["schema"]!="endpoint.firewall.layers/v1":raise ValueError("unexpected layer schema")
    if opaque(layer["host"])!=capture["host"] or opaque(layer["capture"])!=capture["capture"]:
        raise ValueError("policy layers are from another host or capture")
    if not isinstance(layer["views"],list) or len(layer["views"])>2:raise ValueError("invalid policy views")
    findings=[];seen=set();t=stamp(capture["recorded"])
    fw=capture["firewall"]
    effective={r["Name"]:r for r in fw["data"]} if fw and isinstance(fw["data"],list) else {}
    for view in layer["views"]:
        shape(view,"store recorded profiles")
        store=view["store"];dt=stamp(view["recorded"])
        if store not in ("RSOP","PersistentStore") or store in seen:raise ValueError("invalid or duplicate advisory store")
        seen.add(store)
        if dt>t or dt>as_of or dt<t-timedelta(minutes=15):
            findings.append({"store":store,"status":"unbound_time"})
            continue
        profiles=view["profiles"]
        if not isinstance(profiles,list) or len(profiles)>3:raise ValueError("invalid profile list")
        names=set()
        for r in profiles:
            shape(r,"Name Enabled DefaultInboundAction")
            name=r["Name"]
            if name not in ("Domain","Private","Public") or name in names:raise ValueError("invalid or duplicate profile")
            names.add(name)
            active=effective.get(name)
            for field,valid in (("Enabled",(True,False,None)),("DefaultInboundAction",("Allow","Block","NotConfigured",None))):
                value=r[field]
                if field=="Enabled" and value is not None and type(value) is not bool:raise ValueError("invalid enabled field")
                if value not in valid:raise ValueError("invalid inbound enum")
                if value in (None,"NotConfigured"):status="advisory_unconfigured"
                elif not active or verified.get(name+("_enabled" if field=="Enabled" else "_inbound")) not in ("pass","fail","missing"):status="no_effective_evidence"
                elif verified.get(name+("_enabled" if field=="Enabled" else "_inbound"))=="missing":status="effective_unknown"
                elif active[field]!=value:status="layer_differs"
                else:continue
                findings.append(dict(store=store,profile=name,setting=field,status=status))
    return findings

def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("baseline","capture","layers"):p.add_argument(k,type=Path)
    p.add_argument("--baseline-sha256",required=True); p.add_argument("--as-of",required=True);a=p.parse_args()
    try:
        b=read(a.baseline,a.baseline_sha256);c=read(a.capture);now=stamp(a.as_of)
        r=report(b,c,now);ad=layer_check(read(a.layers),c,now,{x['control']:x['status'] for x in r['controls']})
        print(json.dumps(dict(effective=r,advisory=ad),sort_keys=True));return int(not r["ready"])
    except (OSError,ValueError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
