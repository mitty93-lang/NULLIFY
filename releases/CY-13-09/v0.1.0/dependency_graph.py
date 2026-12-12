# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Render a declared asset dependency inventory as portable GraphML."""
import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CREDIT="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
ATTR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
NS="http://graphml.graphdrawing.org/xmlns"
LIMIT=8*1024*1024
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9._:@/-]{0,127}")
EXPOSURE={"internal","external","partner","unrecorded"}
NODE_KEYS=("asset_id","label","owner","exposure")
EDGE_KEYS=("relationship","evidence")
GRAPH_KEYS=("attribution","inventory_sha256")


def unique(items):
    out={}
    for k,v in items:
        if k in out: raise ValueError("duplicate JSON key")
        out[k]=v
    return out


def bad_constant(_):
    raise ValueError("invalid JSON constant")


def raw_input(path):
    if not path.is_file(): raise ValueError("inventory must be a regular file")
    with path.open("rb") as f: raw=f.read(LIMIT+1)
    if len(raw)>LIMIT: raise ValueError("inventory exceeds 8 MiB")
    return raw


def fields(obj,keys,label):
    if not isinstance(obj,dict) or obj.keys()!=set(keys):
        raise ValueError("invalid "+label)
    return obj


def identifier(v):
    if not isinstance(v,str) or not ID.fullmatch(v):
        raise ValueError("invalid identifier")
    return v


def title(v):
    if (not isinstance(v,str) or not v.strip() or len(v)>160 or any(
        not (32<=ord(c)<=0xd7ff or 0xe000<=ord(c)<=0xfffd or 0x10000<=ord(c)<=0x10ffff)
        for c in v
    )):
        raise ValueError("invalid asset label")
    return v.strip()


def parse(raw):
    data=fields(json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique,
                          parse_constant=bad_constant),("assets","dependencies"),"inventory")
    assets,edges={},{}
    if not isinstance(data["assets"],list) or not 1<=len(data["assets"])<=10_000:
        raise ValueError("inventory needs 1–10,000 assets")
    if not isinstance(data["dependencies"],list) or len(data["dependencies"])>100_000:
        raise ValueError("inventory supports up to 100,000 dependencies")
    for row in data["assets"]:
        r=fields(row,("id","label","owner","exposure"),"asset")
        n=identifier(r["id"]); owner=identifier(r["owner"])
        exp=identifier(r["exposure"])
        if n in assets or exp not in EXPOSURE:
            raise ValueError("duplicate asset or invalid exposure label")
        assets[n]=(n,title(r["label"]),owner,exp)
    for row in data["dependencies"]:
        e=fields(row,("from","to","relationship","evidence"),"dependency")
        src,dst,rel,ref=(identifier(e[k]) for k in ("from","to","relationship","evidence"))
        key=src,dst,rel
        if src not in assets or dst not in assets or src==dst:
            raise ValueError("unknown endpoint or self-dependency")
        if key in edges: raise ValueError("duplicate dependency for endpoint pair and relationship")
        edges[key]=ref
    return assets,edges


def element(parent,tag,**attrs):
    return ET.SubElement(parent,tag,attrs)


def data(parent,keys,values):
    for key,value in zip(keys,values):
        element(parent,"data",key=key).text=value


def export(raw):
    assets,edges=parse(raw)
    root=ET.Element("graphml",{"xmlns":NS})
    for scope,keys in (("graph",GRAPH_KEYS),("node",NODE_KEYS),("edge",EDGE_KEYS)):
        for k in keys:
            element(root,"key",**{"id":k,"for":scope,"attr.name":k,"attr.type":"string"})
    g=element(root,"graph",id="asset_dependencies",edgedefault="directed")
    data(g,GRAPH_KEYS,(ATTR,hashlib.sha256(raw).hexdigest()))
    names={}
    for j,n in enumerate(sorted(assets)):
        opaque=names[n]="n"+str(j)
        data(element(g,"node",id=opaque),NODE_KEYS,assets[n])
    for j,((src,dst,rel),ref) in enumerate(sorted(edges.items())):
        data(element(g,"edge",id="e"+str(j),source=names[src],target=names[dst]),EDGE_KEYS,(rel,ref))
    ET.indent(root)
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)+b"\n"


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path)
    args=p.parse_args()
    try:
        graph=export(raw_input(args.inventory))
    except (OSError,ValueError,RecursionError) as err:
        print("dependency graph:",err,file=sys.stderr)
        return 2
    sys.stdout.buffer.write(graph)
    return 0


if __name__=="__main__":
    sys.exit(main())
