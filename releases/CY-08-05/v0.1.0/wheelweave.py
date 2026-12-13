# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""WheelWeave: inventory and verify a local Python wheel without installing it."""
import argparse
import base64
import binascii
import csv
from email import policy
from email.parser import BytesHeaderParser
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
from zipfile import BadZipFile,ZipFile

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
NAME=re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._-]{0,126}[A-Za-z0-9])?")
VERSION=re.compile(r"[A-Za-z0-9][A-Za-z0-9.!+_-]{0,127}")
TAG=re.compile(r"[a-z0-9_]+-[a-z0-9_]+-[a-z0-9_]+",re.ASCII)
REQ=re.compile(r"^([A-Za-z0-9](?:[A-Za-z0-9._-]{0,126}[A-Za-z0-9])?)(?=$|[\s\[\(;@<>=!~])")
INFO=re.compile(r"([A-Za-z0-9_][A-Za-z0-9_.]*)-([A-Za-z0-9.!+_]+)\.dist-info/(METADATA|RECORD|WHEEL)")
ALGS={"sha256":32,"sha384":48,"sha512":64}
ARCHIVE_CAP=128*1024*1024
MEMBER_CAP=64*1024*1024
TOTAL_CAP=256*1024*1024
META_CAP=2*1024*1024


def canonical(s):return re.sub(r"[-_.]+","-",s).lower()


def valid_path(name):
    if (not name or len(name)>1024 or "\\" in name or ":" in name or name.startswith("/")
        or any(ord(c)<32 or ord(c)==127 for c in name)
        or any(p in ("",".","..") for p in name.split("/"))):
        raise ValueError("invalid wheel member path")
    return name


def opened(p):
    if not stat.S_ISREG(p.lstat().st_mode):raise ValueError("input must be a regular non-symlink file")
    fd=os.open(p,os.O_RDONLY|getattr(os,"O_NONBLOCK",0)|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_BINARY",0))
    f=os.fdopen(fd,"rb")
    if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):f.close();raise ValueError("expected a regular input")
    return f


def layout(z):
    members=z.infolist()
    if not 1<=len(members)<=30_000:raise ValueError("wheel member count out of range")
    names=set();files={}
    for m in members:
        if m.orig_filename!=m.filename:raise ValueError("normalized or truncated member name")
        n=valid_path(m.filename[:-1] if m.is_dir() else m.filename)
        if n in names:raise ValueError("duplicate or conflicting wheel member path")
        names.add(n)
        mode=(m.external_attr>>16)&0o170000
        if m.is_dir():
            if mode not in (0,stat.S_IFDIR):raise ValueError("non-directory mode on directory")
            continue
        if mode not in (0,stat.S_IFREG) or m.flag_bits&1:raise ValueError("wheel contains non-regular or encrypted file")
        if m.file_size>MEMBER_CAP:raise ValueError("member exceeds 64 MiB")
        files[n]=m
    if sum(m.file_size for m in files.values())>TOTAL_CAP:raise ValueError("inflated wheel exceeds 256 MiB")
    parents={"/".join(n.split("/")[:i]) for n in files for i in range(1,len(n.split("/")))}
    if parents&files.keys():raise ValueError("file also serves as a directory")
    groups={n.rsplit("/",1)[0] for n in files if INFO.fullmatch(n)}
    if len(groups)!=1:raise ValueError("expected exactly one supported .dist-info directory")
    prefix=next(iter(groups))
    needed={prefix+"/"+f for f in ("METADATA","RECORD","WHEEL")}
    if not needed<=files.keys():raise ValueError("required wheel metadata files missing")
    return files,prefix


def small(z,m):
    if m.file_size>META_CAP:raise ValueError("metadata exceeds 2 MiB")
    with z.open(m) as f:
        b=f.read(META_CAP+1)
    if len(b)>META_CAP:raise ValueError("metadata exceeds 2 MiB")
    return b


def hdr(raw):
    p=BytesHeaderParser(policy=policy.default).parsebytes(raw)
    if p.defects:raise ValueError("invalid metadata header")
    return p


def one(p,k,pattern):
    v=p.get_all(k,[])
    if len(v)!=1 or not pattern.fullmatch(str(v[0])):raise ValueError(f"invalid or repeated {k}")
    return str(v[0])


def details(z,files,pre):
    meta=hdr(small(z,files[pre+"/METADATA"])); wheel=hdr(small(z,files[pre+"/WHEEL"]))
    name=one(meta,"Name",NAME)
    version=one(meta,"Version",VERSION)
    info=INFO.fullmatch(pre+"/METADATA")
    if canonical(info[1])!=canonical(name) or info[2].casefold()!=version.casefold():
        raise ValueError("metadata differs from dist-info name or version")
    wheel_version=one(wheel,"Wheel-Version",re.compile(r"1\.[0-9]{1,3}"))
    tags=[str(x) for x in wheel.get_all("Tag",[])]
    if not 1<=len(tags)<=256 or any(len(t)>200 or not TAG.fullmatch(t) for t in tags):raise ValueError("invalid wheel tags")
    pure=one(wheel,"Root-Is-Purelib",re.compile(r"true|false",re.I)).lower()=="true"
    req=set()
    for x in meta.get_all("Requires-Dist",[]):
        m=REQ.match(str(x))
        if not m:raise ValueError("unrecognized requirement name")
        req.add(canonical(m[1]))
    return {"name":name,"canonical_name":canonical(name),"version":version,
            "wheel_version":wheel_version,"purelib":pure,"tags":sorted(set(tags)),
            "requires_distribution_names":sorted(req)}


def parse_record(raw,record):
    rdr=csv.reader(io.StringIO(raw.decode("utf-8"),newline=""),strict=True);out={}
    for row in rdr:
        if len(row)!=3:raise ValueError("invalid RECORD row")
        path,token,size=row;valid_path(path)
        if path in out:raise ValueError("duplicate RECORD row")
        if path==record:
            if token or size:raise ValueError("RECORD must not contain its own hash or length")
            out[path]=(None,None,None);continue
        algo,sep,encoded=token.partition("=")
        if not sep or algo not in ALGS or not re.fullmatch(r"[A-Za-z0-9_-]+",encoded):
            raise ValueError("RECORD requires canonical base64url SHA-256/384/512 hashes")
        try:d=base64.b64decode(encoded+"="*((-len(encoded))%4),altchars=b"-_",validate=True)
        except binascii.Error as e:raise ValueError("invalid RECORD digest") from e
        if len(d)!=ALGS[algo] or base64.urlsafe_b64encode(d).decode().rstrip("=")!=encoded:
            raise ValueError("noncanonical RECORD digest")
        if not re.fullmatch(r"[0-9]{1,10}",size) or int(size)>MEMBER_CAP:raise ValueError("invalid RECORD length")
        out[path]=(algo,d,int(size))
    if record not in out:raise ValueError("RECORD omits its own row")
    return out


def fingerprint(f,cap,alg):
    h=hashlib.new(alg);total=0
    while True:
        raw=f.read(65536)
        if not raw:break
        total+=len(raw)
        if total>cap:raise ValueError("content exceeded expected size")
        h.update(raw)
    return total,h.digest()


def inspect(p):
    if p.suffix.lower()!=".whl":raise ValueError("expected a .whl file")
    with opened(p) as f:
        before=os.fstat(f.fileno())
        if not 1<=before.st_size<=ARCHIVE_CAP:raise ValueError("wheel size exceeds supported bounds")
        with ZipFile(f) as z:
            files,pre=layout(z);record=pre+"/RECORD"
            package=details(z,files,pre)
            r=parse_record(small(z,files[record]),record)
            legacy={pre+"/RECORD.jws",pre+"/RECORD.p7s"}&files.keys()
            changes=[]
            for path in sorted((files.keys()-r.keys())-legacy):changes.append({"file":path,"result":"unlisted"})
            for path in sorted(r.keys()-files.keys()):changes.append({"file":path,"result":"missing"})
            for path in sorted((r.keys()&files.keys())-{record}):
                a,d,n=r[path]
                if path in legacy:changes.append({"file":path,"result":"legacy_signature_listed"});continue
                if files[path].file_size!=n:changes.append({"file":path,"result":"size_mismatch"});continue
                with z.open(files[path]) as m:
                    size,digest=fingerprint(m,n,a)
                if (size,digest)!=(n,d):changes.append({"file":path,"result":"hash_mismatch"})
        f.seek(0)
        size,digest=fingerprint(f,ARCHIVE_CAP,"sha256");after=os.fstat(f.fileno())
    if (size,after.st_size,after.st_mtime_ns,after.st_ctime_ns)!=(before.st_size,before.st_size,before.st_mtime_ns,before.st_ctime_ns):
        raise ValueError("wheel changed during inspection")
    return {"schema_version":1,"catalogue_id":"CY-08-05","package":package,"archive_sha256":digest.hex(),
            "archive_bytes":size,"archive_files":len(files),"legacy_signature_members":sorted(legacy),
            "record_status":"matches" if not changes else "review","differences":changes}


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("wheel",type=Path)
    try:r=inspect(p.parse_args().wheel)
    except (OSError,BadZipFile,ValueError,TypeError,csv.Error,RuntimeError,RecursionError) as ex:
        p.exit(2,f"{ex}\n")
    print(json.dumps(r,sort_keys=True,indent=2))
    return 3 if r["differences"] else 0


if __name__=="__main__":
    raise SystemExit(main())
