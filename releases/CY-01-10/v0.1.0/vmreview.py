# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse, ipaddress, json, pathlib, sys, xml.etree.ElementTree as ET
ATTR="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
def assess(raw):
    if len(raw)>2*1024*1024: raise ValueError('XML exceeds 2 MiB')
    # Accept UTF-8 only; prohibit DTD/entity declarations before parsing.
    txt=raw.decode('utf-8-sig')
    if '\x00' in txt or '<!DOCTYPE' in txt.upper() or '<!ENTITY' in txt.upper(): raise ValueError('DTD/entity declarations or NUL prohibited')
    root=ET.fromstring(txt)
    if root.tag!='domain': raise ValueError('expected libvirt domain XML')
    devices=root.find('devices')
    if devices is None: return {'status':'INCOMPLETE','findings':[],'unknown':['devices section absent']}
    f=[]; unknown=[]
    def review(code,detail): f.append({'code':code,'detail':detail})
    for g in devices.findall('graphics'):
        if g.get('type') not in ('vnc','spice'): continue
        listeners=g.findall('listen')
        addrs=[]
        if g.get('listen') is not None: addrs.append(g.get('listen'))
        for l in listeners:
            if l.get('type')=='address': addrs.append(l.get('address',''))
            elif l.get('type') not in ('socket','none'): unknown.append('graphics listener requires host evidence')
        if not addrs and not listeners and not g.get('socket'): unknown.append('graphics listener inherited or unspecified')
        for a in addrs:
            try: local=ipaddress.ip_address(a).is_loopback
            except ValueError: local=a.lower()=='localhost'
            if not local: review('GRAPHICS_BIND','Review non-loopback graphics binding and access restrictions')
    for fs in devices.findall('filesystem'):
        if fs.find('readonly') is None: review('WRITABLE_SHARE','Review writable host/guest filesystem sharing')
    for h in devices.findall('hostdev'): review('DEVICE_PASSTHROUGH','Review isolation and device assignment policy')
    for i in devices.findall('interface'):
        if i.get('type') in ('direct','bridge'): review('DIRECT_NETWORK','Review network segmentation for direct/bridge attachment')
    for s in root.findall('seclabel'):
        if s.get('type')=='none': review('NO_SECURITY_LABEL','Review explicitly disabled domain security labeling')
    return {'status':'REVIEW' if f else 'INCOMPLETE' if unknown else 'NO_POLICY_FINDINGS','findings':f,'unknown':unknown,'scope':'Declared XML only; runtime isolation, firewall, authentication and host defaults not verified'}
def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Read-only local libvirt domain XML security review');p.add_argument('xml',type=pathlib.Path);a=p.parse_args(argv)
    try:
        with a.xml.open('rb') as f: r=assess(f.read(2*1024*1024+1))
        print(json.dumps(r,sort_keys=True));return {'NO_POLICY_FINDINGS':0,'REVIEW':1,'INCOMPLETE':2}[r['status']]
    except (OSError,ValueError,ET.ParseError,RecursionError) as e: print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
