# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse, json, pathlib, re, sys
ATTR="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
NAME=re.compile(r'[a-z0-9][a-z0-9+.-]+(?::[a-z0-9][a-z0-9-]*)?\Z')
VERSION=re.compile(r'[0-9][a-zA-Z0-9.+:~\-]*\Z')
def parse(raw):
    if len(raw)>16*1024*1024: raise ValueError('inventory exceeds 16 MiB')
    out={}
    for n,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
        if not line: continue
        fields=line.split('\t')
        if len(fields)!=3: raise ValueError(f'line {n}: expected package, version and status')
        name,ver,status=fields
        if status not in ('not-installed','config-files','half-installed','unpacked','half-configured','triggers-awaited','triggers-pending','installed'): raise ValueError(f'line {n}: invalid status')
        if not NAME.fullmatch(name): raise ValueError(f'line {n}: invalid package name')
        if name in out: raise ValueError(f'line {n}: duplicate package')
        if status=='installed' and not VERSION.fullmatch(ver): raise ValueError(f'line {n}: invalid version')
        out[name]={'version':ver,'status':status}
    if not out: raise ValueError('empty inventory')
    return out
def compare(a,b):
    old={k:v['version'] for k,v in a.items() if v['status']=='installed'};new={k:v['version'] for k,v in b.items() if v['status']=='installed'}
    changed=[{'package':k,'baseline':old[k],'observed':new[k]} for k in sorted(old.keys()&new.keys()) if old[k]!=new[k]]
    added=sorted(new.keys()-old.keys()); missing=sorted(old.keys()-new.keys())
    incomplete=sorted(k for k,v in b.items() if v['status'] not in ('installed','not-installed','config-files'))
    return {'status':'DRIFT' if changed or added or missing else 'REVIEW' if incomplete else 'MATCH','changed':changed,'added':added,'missing':missing,'incomplete_packages':incomplete,'baseline_installed':len(old),'observed_installed':len(new),'scope':'Exact version identity comparison; not vulnerability, upgrade ordering or patch eligibility determination'}
def read(p):
    with p.open('rb') as f:return parse(f.read(16*1024*1024+1))
def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Compare Debian package inventory evidence against a trusted baseline');p.add_argument('baseline',type=pathlib.Path);p.add_argument('observed',type=pathlib.Path);a=p.parse_args(argv)
    try:
        r=compare(read(a.baseline),read(a.observed));print(json.dumps(r,sort_keys=True));return 0 if r['status']=='MATCH' else 1
    except (OSError,ValueError) as e:print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
