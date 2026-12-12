# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse, hashlib, json, pathlib, re, stat, sys, zipfile
ATTR='Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY'
MAX_FILES=10000; MAX_BYTES=2*1024**3

def digest(stream,limit):
    h=hashlib.sha256();n=0
    while True:
        chunk=stream.read(65536)
        if not chunk:break
        n+=len(chunk)
        if n>limit:raise ValueError('file exceeds declared size')
        h.update(chunk)
    return n,h.hexdigest()

def parts(name):
    if not name or '\\' in name or ':' in name or '\x00' in name:raise ValueError('unsupported member name')
    p=name.rstrip('/').split('/')
    if any(x in ('','.','..') or x.endswith((' ','.')) for x in p):raise ValueError('unsafe member path')
    if any(re.fullmatch(r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',x) for x in p):raise ValueError('reserved member path')
    return p

def review(archive,root):
    if root.is_symlink() or not root.is_dir():raise ValueError('restore root must be a regular directory')
    root=root.resolve();results=[];seen=set();total=0
    if archive.stat().st_size>MAX_BYTES:raise ValueError('archive exceeds 2 GiB')
    with zipfile.ZipFile(archive) as z:
        infos=z.infolist()
        if len(infos)>MAX_FILES:raise ValueError('too many members')
        for info in infos:
            p=parts(info.filename);key='/'.join(p).casefold()
            if key in seen:raise ValueError('duplicate or case-colliding member')
            seen.add(key);mode=info.external_attr>>16;kind=stat.S_IFMT(mode)
            if kind not in (0,stat.S_IFREG,stat.S_IFDIR) or info.flag_bits&1:raise ValueError('special or encrypted member not supported')
            if info.is_dir():continue
            total+=info.file_size
            if total>MAX_BYTES:raise ValueError('uncompressed size exceeds 2 GiB')
            target=root;unsafe=False
            for component in p:
                target=target/component
                if target.is_symlink():unsafe=True;break
            if unsafe:results.append({'file':info.filename,'status':'UNSAFE_RESTORE_PATH'});continue
            if not target.exists():results.append({'file':info.filename,'status':'MISSING'});continue
            if not target.is_file():results.append({'file':info.filename,'status':'NOT_REGULAR'});continue
            if target.stat().st_size!=info.file_size:results.append({'file':info.filename,'status':'SIZE_MISMATCH'});continue
            with z.open(info) as a,target.open('rb') as b:
                expected=digest(a,info.file_size);actual=digest(b,info.file_size)
            results.append({'file':info.filename,'status':'MATCH' if expected==actual else 'CONTENT_MISMATCH','expected_sha256':expected[1],'restored_sha256':actual[1]})
    if not results:raise ValueError('no regular files to verify')
    return {'checked':len(results),'matched':sum(r['status']=='MATCH' for r in results),'results':results,'scope':'regular ZIP members only; extra restored files and archive authenticity not assessed'}

def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Read-only ZIP backup versus restored directory verification');p.add_argument('archive',type=pathlib.Path);p.add_argument('restored',type=pathlib.Path);a=p.parse_args(argv)
    try:r=review(a.archive,a.restored);print(json.dumps(r,sort_keys=True));return 0 if r['matched']==r['checked'] else 1
    except (OSError,ValueError,RuntimeError,NotImplementedError,zipfile.BadZipFile) as e:print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
