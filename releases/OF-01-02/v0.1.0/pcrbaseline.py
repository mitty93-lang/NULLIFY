# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Automated development assistance: ChatGPT
import argparse, json, pathlib, re, sys
BANNER="NULLIFY | Adam Joseph Rivers | CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
BANKS={"sha1":40,"sha256":64,"sha384":96,"sha512":128,"sm3_256":64}
def load(path):
    with open(path,"rb") as f: raw=f.read(128*1024+1)
    if len(raw)>128*1024: raise ValueError("PCR export too large")
    bank=None; values={}; seen=set()
    for line in raw.decode("utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"): continue
        m=re.fullmatch(r"([a-z0-9_]+):\s*",line)
        if m:
            bank=m[1]
            if bank not in BANKS or bank in seen: raise ValueError("unknown or duplicate PCR bank")
            seen.add(bank);continue
        m=re.fullmatch(r"[ \t]+([0-9]{1,2})\s*:\s*0x([0-9A-Fa-f]+)\s*",line)
        if not m or bank is None: raise ValueError("invalid PCR record")
        i=int(m[1]);digest=m[2].lower(); key=(bank,i)
        if not 0<=i<=31 or len(digest)!=BANKS[bank] or key in values: raise ValueError("invalid or duplicate PCR value")
        values[key]=digest
    if not values or seen!={k[0] for k in values}: raise ValueError("empty PCR export or bank")
    return values
def compare(base,current):
    return [{"bank":b,"pcr":i,"status":"unexpected" if (b,i) not in base else "missing" if (b,i) not in current else "changed" if base[(b,i)]!=current[(b,i)] else "match"} for b,i in sorted(base.keys()|current.keys())]
def main(argv=None):
    print(BANNER,file=sys.stderr)
    p=argparse.ArgumentParser(description="Compare saved tpm2_pcrread values to a trusted baseline; not remote attestation")
    p.add_argument("baseline",type=pathlib.Path);p.add_argument("current",type=pathlib.Path);a=p.parse_args(argv)
    try: rows=compare(load(a.baseline),load(a.current))
    except (OSError,ValueError,UnicodeError) as e:
        print(json.dumps({"status":"error","error":str(e)}),file=sys.stderr);return 2
    drift=any(r["status"]!="match" for r in rows)
    print(json.dumps({"status":"drift" if drift else "match","pcrs":rows},sort_keys=True));return int(drift)
if __name__=="__main__": sys.exit(main())
