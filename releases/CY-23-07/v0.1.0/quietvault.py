# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""QuietVault: encrypted folder backup and non-overwriting recovery."""
import argparse
import getpass
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
from zipfile import BadZipFile, ZIP_STORED, ZipFile, ZipInfo

CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_BYTES=32*1024*1024
MAX_ENVELOPE=MAX_BYTES+3*1024*1024
MAX_ITEMS=2048
MANIFEST="backup-manifest.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()


def unique(pairs):
    d={}
    for a,b in pairs:
        if a in d:raise ValueError("Duplicate manifest field.")
        d[a]=b
    return d


def valid_path(s):
    if not isinstance(s,str) or len(s.encode("utf-8"))>220:
        raise ValueError("Item path exceeds portable length.")
    items=s.split("/")
    reserved={"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}
    if any(not x or x in (".","..") or x[-1] in " ." or x.split(".")[0].upper() in reserved or
           any(c in '\\:<>|?*"\x00' or ord(c)<32 or ord(c)==127 for c in x) for x in items):
        raise ValueError("Unsupported or unsafe portable item path.")
    if unicodedata.normalize("NFC",s)!=s:raise ValueError("Use Unicode NFC filenames.")
    return s


def identities(paths):
    paths=set(paths)
    if len(paths)!=len({x.casefold() for x in paths}):
        raise ValueError("Portable path names collide when case is ignored.")


def scan(root):
    root=Path(root)
    if root.is_symlink() or not root.is_dir():raise ValueError("Source must be a regular directory.")
    dirs=[];items={};bytes_used=0
    def stop(err):raise err
    for parent,ds,fs in os.walk(root,followlinks=False,onerror=stop):
        ds.sort();fs.sort()
        for name in ds+fs:
            p=Path(parent)/name;rel=valid_path(p.relative_to(root).as_posix())
            meta=p.lstat()
            if len(dirs)+len(items)>=MAX_ITEMS:raise ValueError("Folder exceeds item limit.")
            if stat.S_ISDIR(meta.st_mode):
                dirs.append(rel);continue
            if not stat.S_ISREG(meta.st_mode) or meta.st_nlink!=1:
                raise ValueError("Symbolic links, hard links, and special files are not supported.")
            size=meta.st_size
            if size>MAX_BYTES-bytes_used:raise ValueError("Folder exceeds 32 MiB of file data.")
            fd=os.open(p,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_NONBLOCK",0))
            with os.fdopen(fd,"rb") as f:
                st=os.fstat(f.fileno())
                if not stat.S_ISREG(st.st_mode) or st.st_ino!=meta.st_ino or st.st_dev!=meta.st_dev:
                    raise ValueError("Source changed during backup.")
                b=f.read(size+1)
                end=os.fstat(f.fileno())
            if len(b)!=size or end.st_mtime_ns!=meta.st_mtime_ns:
                raise ValueError("Source changed during backup.")
            bytes_used+=len(b);items[rel]=b
    identities([*dirs,*items])
    return sorted(dirs),items


def build(dirs,files):
    meta={"format":"nullify.quietvault.v1","directories":dirs,
          "files":{k:{"bytes":len(b),"sha256":sha(b)} for k,b in files.items()}}
    out=io.BytesIO()
    with ZipFile(out,"w") as z:
        for name,b in sorted({MANIFEST:canonical(meta),**{"files/"+k:b for k,b in files.items()}}.items()):
            info=ZipInfo(name,(2026,12,13,0,0,0));info.create_system=3;info.external_attr=0o100600<<16
            z.writestr(info,b,compress_type=ZIP_STORED)
    return out.getvalue()


def unpack(raw):
    if len(raw)>MAX_ENVELOPE:raise ValueError("Decrypted archive exceeds the size limit.")
    with ZipFile(io.BytesIO(raw)) as z:
        infos=z.infolist(); names={i.filename for i in infos}
        if len(infos)!=len(names) or MANIFEST not in names or len(infos)>MAX_ITEMS+1:
            raise ValueError("Missing or duplicate backup members.")
        if any(i.compress_type!=ZIP_STORED or i.is_dir() or stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1 for i in infos):
            raise ValueError("Unsupported ZIP member format.")
        if z.getinfo(MANIFEST).file_size>1024*1024:raise ValueError("Manifest too large.")
        m=json.loads(z.read(MANIFEST),object_pairs_hook=unique)
        if not isinstance(m,dict) or set(m)!={"format","directories","files"} or m["format"]!="nullify.quietvault.v1":
            raise ValueError("Unsupported backup manifest.")
        d,f=m["directories"],m["files"]
        if not isinstance(d,list) or not isinstance(f,dict) or len(d)+len(f)>MAX_ITEMS:
            raise ValueError("Unexpected manifest shape or item count.")
        for s in [*d,*f]:valid_path(s)
        if len(set(d))!=len(d) or set(d)&set(f) or names!={MANIFEST,*("files/"+k for k in f)}:
            raise ValueError("Manifest and ZIP members differ.")
        identities([*d,*f])
        for s in [*d,*f]:
            parents=PurePosixPath(s).parents
            if any(str(p)!="." and str(p) not in d for p in parents):
                raise ValueError("Missing parent directory.")
        total=0;data={}
        for s,info in sorted(f.items()):
            n=z.getinfo("files/"+s).file_size
            total+=n
            if (total>MAX_BYTES or not isinstance(info,dict) or set(info)!={"bytes","sha256"} or
                type(info["bytes"]) is not int or info["bytes"]!=n):
                raise ValueError("Unexpected backup member size.")
            b=z.read("files/"+s)
            if sha(b)!=info["sha256"]:raise ValueError("Backup member checksum mismatch.")
            data[s]=b
    return d,data


def encrypt(raw,phrase):
    from pyrage import passphrase,EncryptError
    try:return passphrase.encrypt(raw,phrase)
    except EncryptError:raise ValueError("Could not encrypt the backup.") from None


def check_envelope(data):
    first=data[:250].split(b"\n",4)
    if (len(data)>MAX_ENVELOPE or len(first)<5 or first[0]!=b"age-encryption.org/v1" or
        not re.fullmatch(rb"-> scrypt [A-Za-z0-9+/]{22} (?:1[4-9]|20)",first[1]) or
        not re.fullmatch(rb"[A-Za-z0-9+/]{43}",first[2]) or
        not re.fullmatch(rb"--- [A-Za-z0-9+/]{43}",first[3])):
        raise ValueError("Unsupported age envelope.")


def decrypt(data,phrase):
    from pyrage import passphrase,DecryptError
    check_envelope(data)
    try:return passphrase.decrypt(data,phrase)
    except DecryptError:raise ValueError("Backup authentication failed; check the passphrase and archive.") from None


def seal(source,target,phrase):
    p=Path(target).absolute()
    if p.resolve().is_relative_to(Path(source).resolve()):
        raise ValueError("Place the encrypted backup outside the source tree.")
    dirs,files=scan(source)
    payload=encrypt(build(dirs,files),phrase)
    check_envelope(payload)
    with tempfile.TemporaryDirectory(prefix=".quietvault-",dir=p.parent) as tmp:
        staged=Path(tmp)/"archive"
        fd=os.open(staged,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as f:
            f.write(payload);f.flush();os.fsync(f.fileno())
        os.link(staged,p)
    return receipt(dirs,files,payload)


def open_data(path,phrase):
    with Path(path).open("rb") as f:data=f.read(MAX_ENVELOPE+1)
    dirs,files=unpack(decrypt(data,phrase))
    return dirs,files,data


def receipt(dirs,files,data):
    return {"files":len(files),"directories":len(dirs),"bytes":sum(len(b) for b in files.values()),"age_sha256":sha(data)}


def restore(path,target,phrase):
    dirs,files,data=open_data(path,phrase)
    root=Path(target)
    root.mkdir(mode=0o700)
    try:
        for d in sorted(dirs,key=lambda d:(d.count("/"),d)):
            (root/d).mkdir(mode=0o700)
        for name,b in sorted(files.items()):
            fd=os.open(root/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,"wb") as f:f.write(b)
    except BaseException:
        shutil.rmtree(root)
        raise
    return receipt(dirs,files,data)


def password(from_file,confirm):
    if from_file:
        p=Path(from_file)
        if p.is_symlink() or not p.is_file():raise ValueError("Use a private regular passphrase file.")
        if os.name=="posix" and (p.stat().st_mode&0o077 or p.stat().st_uid!=os.getuid()):
            raise ValueError("Passphrase file must not be readable by other users.")
        with p.open("rb") as f:raw=f.read(1025)
        if len(raw)>1024:raise ValueError("Passphrase file exceeds the size limit.")
        phrase=raw.decode().rstrip("\r\n")
    else:
        if not sys.stdin.isatty():raise ValueError("Use a private terminal or --passphrase-file.")
        phrase=getpass.getpass("Backup passphrase: ")
        if confirm and phrase!=getpass.getpass("Confirm passphrase: "):raise ValueError("Passphrases differ.")
    if not 16<=len(phrase)<=240 or any(ord(c)<32 for c in phrase):
        raise ValueError("Choose a passphrase between 16 and 240 printable characters.")
    return phrase


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    subs=p.add_subparsers(dest="command",required=True)
    for noun in ("backup","verify","restore"):
        x=subs.add_parser(noun);x.add_argument("input")
        if noun!="verify":x.add_argument("output")
        x.add_argument("--passphrase-file")
    a=p.parse_args()
    try:
        phrase=password(a.passphrase_file,a.command=="backup")
        if a.command=="backup":d=seal(a.input,a.output,phrase)
        elif a.command=="restore":d=restore(a.input,a.output,phrase)
        else:d=receipt(*open_data(a.input,phrase))
    except (OSError,ValueError,RuntimeError,ImportError,BadZipFile,RecursionError) as e:
        p.exit(2,"quietvault: "+str(e)+"\n")
    print(json.dumps(d,sort_keys=True))


if __name__=="__main__":
    main()
