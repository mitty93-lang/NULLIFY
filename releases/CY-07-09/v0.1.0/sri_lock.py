# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Build, render, and verify subresource integrity locks for approved local assets."""
import argparse
import base64
import binascii
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
PART=re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}",re.ASCII)
HOST=re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",re.ASCII)
PATH=re.compile(r"/[A-Za-z0-9._~/-]+",re.ASCII)
MODES={"script","module","style"}
ALGORITHMS={"sha384":48,"sha512":64}
FILE_CAP=32*1024*1024
TOTAL_CAP=256*1024*1024
MAX_INPUT=1024*1024


def opened(path):
    if not stat.S_ISREG(path.lstat().st_mode):raise ValueError("input must be a regular non-symlink file")
    fd=os.open(path,os.O_RDONLY|getattr(os,"O_NONBLOCK",0)|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_BINARY",0))
    f=os.fdopen(fd,"rb")
    if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
        f.close();raise ValueError("input must be a regular file")
    return f


def pairs(items):
    out={}
    for key,value in items:
        if key in out:raise ValueError("duplicate JSON key")
        out[key]=value
    return out


def load(path):
    with opened(path) as f: b=f.read(MAX_INPUT+1)
    if len(b)>MAX_INPUT:raise ValueError("lock or manifest exceeds 1 MiB")
    return json.loads(b,object_pairs_hook=pairs)


def checkout(root,name):
    if type(name) is not str or not all(PART.fullmatch(p) for p in name.split("/")):
        raise ValueError("expected a plain local asset path")
    p=root
    for part in name.split("/"):
        p=p/part
        if p.is_symlink():raise ValueError("symlink in local asset path")
    if not p.resolve().is_relative_to(root):raise ValueError("local path leaves the asset root")
    return p


def url(name):
    if type(name) is not str or len(name)>2048 or any(not 33<=ord(c)<=126 for c in name):
        raise ValueError("expected a deployment path or HTTPS URL")
    u=urlsplit(name)
    if not PATH.fullmatch(u.path) or any(s in ("",".","..") for s in u.path.split("/")[1:]):
        raise ValueError("expected a plain absolute deployment path")
    if u.query or u.fragment or name.endswith(("?","#")):
        raise ValueError("query strings and fragments are not supported")
    if name.startswith("/"):
        if name!=u.path:raise ValueError("network-relative URLs are not supported")
    elif (u.scheme!="https" or u.hostname is None
          or f"https://{u.hostname}{u.path}"!=name
          or not all(HOST.fullmatch(k) for k in u.hostname.split("."))):
        raise ValueError("use a canonical lowercase HTTPS hostname, without port or credentials")
    return name


def entries(doc,locked=False):
    fields={"schema_version","algorithm","assets"}
    if type(doc) is not dict or set(doc)!=fields or type(doc["schema_version"]) is not int or doc["schema_version"]!=1:
        raise ValueError("expected schema_version 1 and manifest fields")
    algo=doc["algorithm"]
    if type(algo) is not str or algo not in ALGORITHMS:raise ValueError("algorithm must be sha384 or sha512")
    rows=doc["assets"]
    if type(rows) is not list or not 1<=len(rows)<=512:raise ValueError("expected 1 to 512 asset records")
    names=set();total=0
    for row in rows:
        if type(row) is not dict or set(row)!=({"path","url","kind","bytes","integrity"} if locked else {"path","url","kind"}):
            raise ValueError("unexpected asset fields")
        name=url(row["url"])
        if name in names or type(row["kind"]) is not str or row["kind"] not in MODES:raise ValueError("duplicate deployment URL or invalid asset kind")
        names.add(name)
        if type(row["path"]) is not str or not all(PART.fullmatch(p) for p in row["path"].split("/")):
            raise ValueError("invalid asset path")
        if locked:
            n=row["bytes"];s=row["integrity"]
            if type(n) is not int or not 0<=n<=FILE_CAP or type(s) is not str or not s.startswith(algo+"-"):
                raise ValueError("invalid asset byte count or integrity expression")
            total+=n
            try: raw=base64.b64decode(s.split("-",1)[1],validate=True)
            except binascii.Error as ex:raise ValueError("invalid integrity digest") from ex
            if len(raw)!=ALGORITHMS[algo] or base64.b64encode(raw).decode()!=s.split("-",1)[1]:
                raise ValueError("invalid integrity digest")
    if total>TOTAL_CAP:raise ValueError("total byte count exceeds configured cap")
    return algo,rows


def checksum(root,path,algo,remaining):
    d=hashlib.new(algo);count=0
    with opened(checkout(root,path)) as f:
        before=os.fstat(f.fileno())
        if before.st_size>min(FILE_CAP,remaining):raise ValueError("asset byte cap exceeded")
        while True:
            b=f.read(65536)
            if not b:break
            count+=len(b)
            if count>min(FILE_CAP,remaining):raise ValueError("asset byte cap exceeded")
            d.update(b)
        after=os.fstat(f.fileno())
    if (count,after.st_size,after.st_mtime_ns,after.st_ctime_ns)!=(before.st_size,before.st_size,before.st_mtime_ns,before.st_ctime_ns):
        raise ValueError("asset changed while reading")
    sha=base64.b64encode(d.digest()).decode("ascii")
    return count,algo+"-"+sha


def build(doc,root):
    algo,rows=entries(doc)
    out=[]; budget=TOTAL_CAP
    for row in rows:
        n,tag=checksum(root,row["path"],algo,budget)
        budget-=n
        out.append({**row,"bytes":n,"integrity":tag})
    return {"schema_version":1,"algorithm":algo,"assets":out}


def verify(doc,root):
    algo,rows=entries(doc,locked=True)
    budget=TOTAL_CAP;merged=[]
    for row in rows:
        try:
            size,tag=checksum(root,row["path"],algo,budget);budget-=size
            ok=(size,tag)==(row["bytes"],row["integrity"])
            merged.append({"url":row["url"],"status":"match" if ok else "changed","bytes":size})
        except FileNotFoundError:
            merged.append({"url":row["url"],"status":"missing"})
    return {"schema_version":1,"algorithm":algo,"assets":merged,
            "matched":sum(r["status"]=="match" for r in merged),"total":len(merged)}


def render(doc):
    _,rows=entries(doc,locked=True);html=[]
    for row in rows:
        ref=escape(row["url"],quote=True);integrity=escape(row["integrity"],quote=True)
        cors=' crossorigin="anonymous"' if ref.startswith("https://") else ""
        if row["kind"]=="style":
            html.append(f'<link rel="stylesheet" href="{ref}" integrity="{integrity}"{cors}>')
        else:
            load_attr=' type="module"' if row["kind"]=="module" else ' defer'
            html.append(f'<script src="{ref}" integrity="{integrity}"{cors}{load_attr}></script>')
    return "\n".join(html)+"\n"


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    for mode in ("build","render","verify"):
        c=sub.add_parser(mode)
        c.add_argument("document",type=Path)
        if mode!="render":c.add_argument("--root",required=True,type=Path)
    a=p.parse_args(argv)
    try:
        doc=load(a.document)
        if a.action=="render":print(render(doc),end="");return 0
        root=a.root.resolve(strict=True)
        if not root.is_dir():raise ValueError("asset root must be a directory")
        result=build(doc,root) if a.action=="build" else verify(doc,root)
        print(json.dumps(result,indent=2,sort_keys=True))
        return 3 if a.action=="verify" and result["matched"]!=result["total"] else 0
    except (OSError,ValueError,TypeError,RecursionError) as ex:
        p.exit(2,f"{ex}\n")


if __name__=="__main__":
    raise SystemExit(main())
