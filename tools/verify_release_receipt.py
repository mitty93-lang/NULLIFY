# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Data-only, bounded NULLIFY archive receipt verifier."""
import hashlib, io, json, re, stat, sys, zipfile
from pathlib import Path, PurePosixPath

MAX_ARCHIVE=8*1024*1024
MAX_MEMBER=8*1024*1024
MAX_TOTAL=32*1024*1024
ROOT=Path.cwd()
def demand(ok,message):
    if not ok: raise ValueError(message)
def read(path,limit):
    demand(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(ROOT),"unsafe or missing file")
    with path.open("rb") as f: data=f.read(limit+1)
    demand(len(data)<=limit,"file exceeds verification bound")
    return data
def inspect(path,receipt):
    rid=receipt["catalogue_id"];v=receipt["version"]
    demand(re.fullmatch(r"(?:CY|OF)-[0-9]{2}-[0-9]{2}",rid) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",v),"invalid receipt coordinates")
    demand(path==ROOT/"releases"/rid/f"release-evidence-v{v}.json","receipt path mismatch")
    tests=receipt["build_tests"]
    demand(type(tests["passed"]) is int and tests["passed"]>0 and tests["failed"]==0 and tests["rerun_from_zip"] is True,"missing qualification evidence")
    raw=read(path.parent/f"NULLIFY-{rid}-v{v}.zip",MAX_ARCHIVE)
    digest=hashlib.sha256(raw).hexdigest()
    demand(digest==receipt["archive_sha256"],"archive digest mismatch")
    expected_blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
    demand(expected_blob==receipt["archive_git_blob"],"archive blob mismatch")
    seen=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        listing=z.infolist()
        demand(1<=len(listing)<=512 and sum(r.file_size for r in listing)<=MAX_TOTAL,"archive exceeds member bounds")
        for r in listing:
            name=r.filename;p=PurePosixPath(name)
            demand(name not in seen and not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name and not r.is_dir(),"unsafe or duplicate member")
            demand(r.file_size<=MAX_MEMBER and stat.S_IFMT(r.external_attr>>16) in (0,stat.S_IFREG) and not (r.flag_bits&1),"unsupported file type or size")
            seen.add(name)
            demand(z.read(r)==read(path.parent/f"v{v}"/p,MAX_MEMBER),"archive/source member mismatch")
        demand({"LICENSE","NOTICE","README.md","SHA256SUMS"}<=seen,"required member missing")
        demand(z.read("LICENSE")==read(ROOT/"LICENSE-NULLIFY-ATTRIBUTION",MAX_MEMBER),"release license mismatch")
    return rid,digest,len(seen)
def main():
    latest=max((p for p in (ROOT/"catalogue").glob("manifest-v*.json") if re.fullmatch(r"manifest-v[0-9]+\.[0-9]+\.[0-9]+\.json",p.name)),key=lambda p:tuple(map(int,p.stem.removeprefix("manifest-v").split("."))))
    candidates=list((ROOT/"releases").glob("*/release-evidence-v*.json"))
    demand(len(candidates)<=1500,"too many release receipts")
    matches=[]
    for receipt in sorted(candidates):
        doc=json.loads(read(receipt,65536))
        if doc.get("catalogue")=="catalogue/"+latest.name:matches.append((receipt,doc))
    demand(len(matches)==1,"latest catalogue must have exactly one canonical release receipt")
    rid,digest,members=inspect(*matches[0])
    manifest=json.loads(read(latest,2*1024*1024))
    entries=[x for x in manifest["entries"] if x["id"]==rid]
    demand(len(entries)==1 and entries[0]["package_sha256"]==digest,"catalogue digest mismatch")
    print(f"{latest.name}: {rid}, {members} member paths, sha256={digest}; data-only check")
if __name__=="__main__":
    try:main()
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile) as e:
        print("Verification failed:",e,file=sys.stderr);sys.exit(1)
