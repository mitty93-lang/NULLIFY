# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Generate a CycloneDX 1.5 inventory from an npm v2 or v3 lockfile."""
import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

CREDIT = "Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
NAME = re.compile(r"(?:@[A-Za-z0-9][A-Za-z0-9._-]*/)?[A-Za-z0-9][A-Za-z0-9._-]*")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?(?:\+[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?")
HASHES = {"sha256": ("SHA-256",32), "sha384": ("SHA-384",48), "sha512": ("SHA-512",64)}
LIMIT = 32 * 1024 * 1024


def no_duplicates(fields):
    result = {}
    for key,value in fields:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key]=value
    return result


def sri(integrity):
    result=set()
    if not isinstance(integrity,str):
        return []
    for token in integrity.split():
        algorithm, sep, body=token.partition("-")
        if not sep or algorithm not in HASHES:
            continue
        label,size=HASHES[algorithm]
        try:
            value=base64.b64decode(body,validate=True)
        except (ValueError,binascii.Error):
            continue
        if len(value)==size:
            result.add((label,value.hex()))
    return [dict(alg=label,content=hex_digest) for label,hex_digest in sorted(result)]


def component(package_path, entry):
    if entry.get("link") is True or not package_path:
        return None
    parts=package_path.split("/")
    if any(p in ("", ".", "..") for p in parts) or "\\" in package_path or "node_modules" not in parts:
        return None
    leaf = "/".join(parts[len(parts)-parts[::-1].index("node_modules"):])
    explicit = entry.get("name",leaf)
    ver=entry.get("version")
    if not isinstance(explicit,str) or not isinstance(ver,str) or len(explicit)>214 or len(ver)>250 or not NAME.fullmatch(explicit) or not VERSION.fullmatch(ver):
        return None
    if not NAME.fullmatch(leaf):
        return None
    group,sep,name=explicit.rpartition("/")
    package_id=quote(explicit,safe="/")
    item={"type":"library","bom-ref":"urn:nullify:npm-slot:"+hashlib.sha256(package_path.encode()).hexdigest(),
          "name":name,"version":ver,"purl":"pkg:npm/"+package_id+"@"+quote(ver,safe=""),
          "properties":[{"name":"nullify:npm:install-path-sha256","value":hashlib.sha256(package_path.encode()).hexdigest()}]}
    if sep:
        item["group"]=group
    for flag in ("dev","optional","devOptional","inBundle"):
        if entry.get(flag) is True:
            item["properties"].append({"name":"nullify:npm:"+flag,"value":"true"})
    hashes=sri(entry.get("integrity"))
    if hashes:
        item["hashes"]=hashes
    return item


def generate(doc):
    if not isinstance(doc,dict) or type(doc.get("lockfileVersion")) is not int or doc["lockfileVersion"] not in (2,3):
        raise ValueError("expected npm lockfileVersion 2 or 3")
    pkgs=doc.get("packages")
    if not isinstance(pkgs,dict):
        raise ValueError("expected a packages map")
    components=[]
    skipped=0
    for index,(path,entry) in enumerate(sorted(pkgs.items()),1):
        if not isinstance(entry,dict):
            raise ValueError(f"malformed package entry #{index}")
        if not path:
            continue
        item=component(path,entry)
        if item is None:
            skipped+=1
        else:
            components.append(item)
    return {"bomFormat":"CycloneDX","specVersion":"1.5","version":1,
            "metadata":{"properties":[
                {"name":"nullify:npm:lockfile-version","value":str(doc["lockfileVersion"])},
                {"name":"nullify:npm:skipped-entries","value":str(skipped)}
            ]},"components":components}


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("lockfile",type=Path)
    args=p.parse_args()
    try:
        if not args.lockfile.is_file():
            raise ValueError("expected a regular lockfile")
        with args.lockfile.open("rb") as f:
            data=f.read(LIMIT+1)
        if len(data)>LIMIT:
            raise ValueError("lockfile exceeds 32 MiB")
        doc=json.loads(data.decode("utf-8-sig"),object_pairs_hook=no_duplicates)
        print(json.dumps(generate(doc),indent=2,sort_keys=True))
    except (OSError,ValueError,RecursionError) as exc:
        print(f"lockfile rejected: {exc}",file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
