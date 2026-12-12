# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Automated development assistance: ChatGPT
import argparse, json, sys, pathlib
BANNER="NULLIFY | Adam Joseph Rivers | CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError("duplicate JSON key")
        result[k]=v
    return result
def load(path):
    with open(path,"rb") as f: raw=f.read(8*1024*1024+1)
    if len(raw)>8*1024*1024: raise ValueError("input too large")
    obj=json.loads(raw,object_pairs_hook=unique)
    if not isinstance(obj,dict) or not isinstance(obj.get("Devices"),list) or not obj["Devices"]: raise ValueError("nonempty Devices list required")
    devices={}
    for d in obj["Devices"]:
        if not isinstance(d,dict): raise ValueError("invalid device")
        k=d.get("DeviceId");v=d.get("Version")
        if not isinstance(k,str) or not k.strip() or k in devices or not isinstance(v,str) or not v.strip(): raise ValueError("unique DeviceId and Version strings required")
        devices[k]=v
    return devices
def compare(base,current):
    return [{"device_id":k,"baseline_version":base.get(k),"current_version":current.get(k),"status":"added" if k not in base else "missing" if k not in current else "changed" if base[k]!=current[k] else "match"} for k in sorted(base.keys()|current.keys())]
def main(argv=None):
    print(BANNER,file=sys.stderr)
    p=argparse.ArgumentParser(description="Compare fwupd JSON firmware inventories against a trusted baseline")
    p.add_argument("baseline",type=pathlib.Path);p.add_argument("current",type=pathlib.Path);a=p.parse_args(argv)
    try: rows=compare(load(a.baseline),load(a.current))
    except (OSError,ValueError,UnicodeError,RecursionError) as e:
        print(json.dumps({"status":"error","error":str(e)}),file=sys.stderr);return 2
    drift=any(r["status"]!="match" for r in rows)
    print(json.dumps({"status":"drift" if drift else "match","devices":rows},sort_keys=True));return int(drift)
if __name__=="__main__": sys.exit(main())
