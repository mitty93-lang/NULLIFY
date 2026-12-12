# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse, hashlib, json, os, pathlib, stat, sys
ATTR="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
def snapshot(root):
    root=pathlib.Path(root)
    if root.is_symlink() or not root.is_dir(): raise ValueError('root must be a real directory')
    out={}; skipped=[]
    def fail(e): raise e
    for folder,dirs,files in os.walk(root,followlinks=False,onerror=fail):
        p=pathlib.Path(folder)
        for n in dirs[:]:
            if (p/n).is_symlink(): dirs.remove(n); skipped.append((p/n).relative_to(root).as_posix())
        for n in sorted(files):
            f=p/n; rel=f.relative_to(root).as_posix(); s=f.lstat()
            if not stat.S_ISREG(s.st_mode): skipped.append(rel); continue
            h=hashlib.sha256()
            with f.open('rb') as stream:
                for chunk in iter(lambda:stream.read(1024*1024),b''): h.update(chunk)
            after=f.lstat()
            if (s.st_size,s.st_mtime_ns,s.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino): raise ValueError('file changed during read: '+rel)
            out[rel]={'sha256':h.hexdigest(),'size':s.st_size}
    return {'schema':'nullify-fim-v1','files':out,'skipped':sorted(skipped)}
def validate(d):
    if not isinstance(d,dict) or d.get('schema')!='nullify-fim-v1' or not isinstance(d.get('files'),dict) or not isinstance(d.get('skipped'),list): raise ValueError('invalid baseline')
    for k,v in d['files'].items():
        if not isinstance(k,str) or not isinstance(v,dict) or not isinstance(v.get('sha256'),str) or len(v['sha256'])!=64 or any(c not in '0123456789abcdef' for c in v['sha256']) or type(v.get('size')) is not int or v['size']<0: raise ValueError('invalid file record')
    return d
def compare(old,new):
    a,b=validate(old)['files'],validate(new)['files']; added=sorted(b.keys()-a.keys()); missing=sorted(a.keys()-b.keys()); changed=sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]); incomplete=bool(old['skipped'] or new['skipped']); return {'added':added,'missing':missing,'changed':changed,'skipped':new['skipped'],'baseline_skipped':old['skipped'],'status':'DRIFT' if added or missing or changed else 'INCOMPLETE' if incomplete else 'MATCH'}
def main(argv=None):
    print(ATTR,file=sys.stderr); p=argparse.ArgumentParser(); p.add_argument('mode',choices=['snapshot','check']);p.add_argument('root',type=pathlib.Path);p.add_argument('baseline',type=pathlib.Path);a=p.parse_args(argv)
    try:
        if a.baseline.resolve().is_relative_to(a.root.resolve()): raise ValueError('baseline must be outside monitored root')
        current=snapshot(a.root)
        if a.mode=='snapshot':
            with a.baseline.open('x',encoding='utf8') as f: json.dump(current,f,indent=2,sort_keys=True)
            print(json.dumps({'status':'SNAPSHOT','files':len(current['files']),'skipped':current['skipped']}));return 2 if current['skipped'] else 0
        result=compare(json.loads(a.baseline.read_text()),current);print(json.dumps(result));return {'MATCH':0,'DRIFT':1,'INCOMPLETE':2}[result['status']]
    except (OSError,ValueError,TypeError) as e: print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
