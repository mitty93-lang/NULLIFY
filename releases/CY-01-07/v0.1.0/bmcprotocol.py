# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse,json,sys,pathlib
ATTR="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
PROTOCOLS=('HTTP','HTTPS','IPMI','SSH','SNMP','Telnet','KVMIP','VirtualMedia')
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d
def load(path):
    with pathlib.Path(path).open('rb') as f:
        b=f.read(4*1024*1024+1)
    if len(b)>4*1024*1024: raise ValueError('export exceeds 4 MiB')
    return json.loads(b,object_pairs_hook=unique)
def assess(data):
    if not isinstance(data,dict): raise ValueError('expected Redfish ManagerNetworkProtocol object')
    if '@odata.type' in data and (not isinstance(data['@odata.type'],str) or not data['@odata.type'].startswith('#ManagerNetworkProtocol.')): raise ValueError('unexpected Redfish resource type')
    states={}; findings=[]
    for p in PROTOCOLS:
        obj=data.get(p)
        if obj is not None and not isinstance(obj,dict): raise ValueError('invalid protocol object: '+p)
        enabled=obj.get('ProtocolEnabled') if obj is not None else None
        if enabled is not None and type(enabled) is not bool: raise ValueError('ProtocolEnabled must be boolean or null: '+p)
        states[p]='enabled' if enabled is True else 'disabled' if enabled is False else 'unknown'
    for p in ('HTTP','Telnet','IPMI','SNMP'):
        if states[p]=='enabled': findings.append({'protocol':p,'severity':'review','message':'Review business need, transport protections and management-network isolation; vendor behavior may differ.'})
    if states['HTTPS']=='disabled': findings.append({'protocol':'HTTPS','severity':'review','message':'HTTPS is reported disabled; confirm intended secure management transport.'})
    unknown=[p for p,s in states.items() if s=='unknown']
    return {'status':'REVIEW' if findings else 'INCOMPLETE' if unknown else 'NO_POLICY_FINDINGS','states':states,'findings':findings,'unknown':unknown,'coverage':'Exported configuration only; no reachability, TLS, authentication or live device tests.'}
def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Review a local Redfish ManagerNetworkProtocol JSON export');p.add_argument('export',type=pathlib.Path);a=p.parse_args(argv)
    try:
        r=assess(load(a.export));print(json.dumps(r,sort_keys=True));return {'NO_POLICY_FINDINGS':0,'REVIEW':1,'INCOMPLETE':2}[r['status']]
    except (ValueError,OSError,TypeError,RecursionError) as e: print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
