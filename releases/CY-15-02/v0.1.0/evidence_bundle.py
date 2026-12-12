# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Build or verify an offline evidence transfer package without extracting it."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zipfile import BadZipFile,ZipFile,ZipInfo,ZIP_STORED

CREDIT="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT=64*1024*1024
META=256*1024
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
HEX=re.compile(r"[0-9a-f]{64}")
STAMP=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
SCHEMA="nullify.evidence-transfer.v1"


def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError("duplicate JSON key")
        result[k]=v
    return result


def json_read(raw):
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique)


def json_bytes(x):
    return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode("utf-8")


def fields(obj,keys):
    if not isinstance(obj,dict) or obj.keys()!=set(keys.split()):
        raise ValueError("invalid manifest shape")
    return obj


def name(x):
    if not isinstance(x,str) or not ID.fullmatch(x): raise ValueError("invalid evidence identifier")
    return x


def custody(d):
    case,sender,receiver=(name(d[k]) for k in ("case","prepared_by","intended_recipient"))
    recorded=d["prepared_at"]
    if not isinstance(recorded,str) or not STAMP.fullmatch(recorded):
        raise ValueError("prepared_at requires UTC seconds, e.g. 2026-12-12T15:00:00Z")
    datetime.fromisoformat(recorded[:-1]+"+00:00")
    return dict(case=case,prepared_by=sender,intended_recipient=receiver,prepared_at=recorded)


def read_regular(path,cap):
    initial=path.lstat()
    if not stat.S_ISREG(initial.st_mode): raise ValueError("input must be a regular file, not a link")
    with os.fdopen(os.open(path,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_NONBLOCK",0)|getattr(os,"O_BINARY",0)),"rb") as f:
        s=os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or (s.st_dev,s.st_ino)!=(initial.st_dev,initial.st_ino):
            raise ValueError("file identity changed before reading")
        raw=f.read(cap+1)
        after=os.fstat(f.fileno())
    if len(raw)>cap: raise ValueError("input byte limit exceeded")
    if (s.st_size,s.st_mtime_ns,s.st_ctime_ns)!=(after.st_size,after.st_mtime_ns,after.st_ctime_ns):
        raise ValueError("file changed while reading")
    return raw


def source(root,value):
    if (not isinstance(value,str) or len(value)>1024 or "\\" in value or
        any(not ID.fullmatch(x) or x in (".","..") for x in value.split("/"))):
        raise ValueError("source needs a relative path of simple names")
    if not root.is_dir() or root.is_symlink(): raise ValueError("source root must be a directory, not a link")
    base=root.resolve(strict=True)
    p=base
    for component in value.split("/"):
        p=p/component
        if p.is_symlink() or (hasattr(p,"is_junction") and p.is_junction()):
            raise ValueError("source path contains a link")
    if not p.resolve(strict=True).is_relative_to(base): raise ValueError("source escapes root")
    return p


def entries(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=128:
        raise ValueError("expected 1–128 evidence entries")
    return rows


def sha(buf):
    return hashlib.sha256(buf).hexdigest()


def member(key):
    return "evidence/"+key+".bin"


def put(z,filename,data):
    item=ZipInfo(filename,(1980,1,1,0,0,0))
    item.create_system=3; item.external_attr=0o100600<<16
    z.writestr(item,data,compress_type=ZIP_STORED)


def make(root,plan,out):
    d=fields(json_read(read_regular(plan,META)),"case prepared_by intended_recipient prepared_at items")
    m=dict(schema=SCHEMA,attribution=CREDIT,**custody(d),items=[])
    selected={}
    for item in entries(d["items"]):
        r=fields(item,"id path"); key=name(r["id"])
        if key.casefold() in selected: raise ValueError("duplicate evidence ID")
        selected[key.casefold()]=(key,source(root,r["path"]))
    total=0
    with tempfile.TemporaryDirectory(prefix=".evidence-",dir=out.parent) as scratch:
        tmp=Path(scratch,"copy.zip")
        with ZipFile(tmp,"x") as z:
            for key,p in sorted(selected.values()):
                raw=read_regular(p,LIMIT-total);total+=len(raw)
                m["items"].append(dict(id=key,size=len(raw),sha256=sha(raw)))
                put(z,member(key),raw)
            put(z,"MANIFEST.json",json_bytes(m))
        result=verify(tmp)
        os.link(tmp,out)
    return result


def verify(package,expected=None):
    cap=LIMIT+META+65536
    raw=read_regular(package,cap)
    digest=sha(raw)
    if expected is not None and (not HEX.fullmatch(expected) or expected!=digest):
        raise ValueError("archive digest mismatch")
    import io
    with ZipFile(io.BytesIO(raw),"r") as z:
        index={}
        for info in z.infolist():
            if (info.filename in index or info.compress_type!=ZIP_STORED or info.flag_bits&1
                    or info.is_dir() or stat.S_ISLNK(info.external_attr>>16)):
                raise ValueError("unexpected ZIP entry type or duplicate name")
            index[info.filename]=info
        manifest=index.get("MANIFEST.json")
        if not manifest or manifest.file_size>META: raise ValueError("missing or oversized manifest")
        d=fields(json_read(z.read(manifest)),"schema attribution case prepared_by intended_recipient prepared_at items")
        if d["schema"]!=SCHEMA or d["attribution"]!=CREDIT: raise ValueError("invalid manifest identity")
        custody(d); keys={"MANIFEST.json"}; ids=set(); total=0
        for item in entries(d["items"]):
            r=fields(item,"id size sha256"); key=name(r["id"]); path=member(key)
            size=r["size"]; expected_hash=r["sha256"]
            if (key.casefold() in ids or type(size) is not int or size<0
                    or not isinstance(expected_hash,str) or not HEX.fullmatch(expected_hash)):
                raise ValueError("invalid or duplicate item metadata")
            ids.add(key.casefold());keys.add(path);total+=size
            if total>LIMIT or path not in index or index[path].file_size!=size:
                raise ValueError("missing or incorrectly sized bundle member")
            if sha(z.read(index[path]))!=expected_hash: raise ValueError("member digest mismatch")
        if keys!=index.keys(): raise ValueError("unexpected bundle members")
    return dict(case=d["case"],archive_sha256=digest,verified_items=len(ids),verified_bytes=total)


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__); modes=p.add_subparsers(dest="mode",required=True)
    b=modes.add_parser("build"); b.add_argument("root",type=Path);b.add_argument("plan",type=Path);b.add_argument("output",type=Path)
    v=modes.add_parser("verify");v.add_argument("archive",type=Path);v.add_argument("--expected-sha256")
    a=p.parse_args()
    try:
        result=make(a.root,a.plan,a.output) if a.mode=="build" else verify(a.archive,a.expected_sha256)
    except (OSError,ValueError,RuntimeError,RecursionError,BadZipFile) as e:
        print("evidence bundle:",e,file=sys.stderr);return 2
    print(json.dumps(result,indent=2,sort_keys=True));return 0


if __name__=="__main__":
    sys.exit(main())
