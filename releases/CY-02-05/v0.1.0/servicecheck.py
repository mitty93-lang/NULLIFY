# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse,json,pathlib,sys
ATTR="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
POLICY={
'NoNewPrivileges':{'yes'},'PrivateTmp':{'yes','disconnected'},'PrivateDevices':{'yes'},
'ProtectSystem':{'strict'},'ProtectHome':{'yes','read-only','tmpfs'},
'ProtectKernelTunables':{'yes'},'ProtectKernelModules':{'yes'},'ProtectControlGroups':{'yes'},
'RestrictSUIDSGID':{'yes'},'RestrictRealtime':{'yes'}}
def parse(raw):
    if len(raw)>1024*1024: raise ValueError('export exceeds 1 MiB')
    out={}
    for n,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
        if not line:continue
        key,sep,val=line.partition('=')
        if not sep or not key or not key.isascii() or not key.isalnum():raise ValueError(f'line {n}: invalid property')
        if key in out:raise ValueError(f'line {n}: duplicate property')
        out[key]=val
    if not out:raise ValueError('empty export')
    return out
def assess(props):
    findings=[];unknown=[];passed=[]
    for k,allowed in POLICY.items():
        if k not in props or props[k]=='':unknown.append(k)
        elif props[k] in allowed:passed.append(k)
        else:findings.append({'property':k,'reported':props[k],'preferred':sorted(allowed),'message':'Review service compatibility and intended hardening baseline'})
    return {'status':'REVIEW' if findings else 'INCOMPLETE' if unknown else 'BASELINE_MATCH','findings':findings,'unknown':unknown,'matched':passed,'scope':'Reported properties only; no runtime sandbox, exploit resistance or compliance certification'}
def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Read-only systemd service hardening evidence review');p.add_argument('export',type=pathlib.Path);a=p.parse_args(argv)
    try:
        with a.export.open('rb') as f:r=assess(parse(f.read(1024*1024+1)))
        print(json.dumps(r,sort_keys=True));return {'BASELINE_MATCH':0,'REVIEW':1,'INCOMPLETE':2}[r['status']]
    except (OSError,ValueError) as e:print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
