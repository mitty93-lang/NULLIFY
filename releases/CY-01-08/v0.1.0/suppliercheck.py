# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse, hashlib, json, pathlib, re, sys
ATTR='Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY'
LIMIT=2*1024*1024; FILE_LIMIT=64*1024*1024; TOTAL_LIMIT=512*1024*1024
REQUIRED=('origin','receipt')
def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('duplicate JSON field: '+k)
        result[k]=v
    return result

def parse(path):
    with path.open('rb') as f:raw=f.read(LIMIT+1)
    if len(raw)>LIMIT:raise ValueError('manifest exceeds 2 MiB')
    obj=json.loads(raw,object_pairs_hook=unique)
    if not isinstance(obj,dict) or not isinstance(obj.get('components'),list) or not 1<=len(obj['components'])<=1000:raise ValueError('expected 1..1000 components')
    return obj['components']

def safe_path(root,value):
    if not isinstance(value,str) or not value or '\\' in value or ':' in value or '\x00' in value:raise ValueError('invalid relative evidence path')
    p=root
    for part in value.split('/'):
        if part in ('','.','..'):raise ValueError('invalid relative evidence path')
        p=p/part
        if p.is_symlink():raise ValueError('symlink evidence path')
    return p

def review(components,root):
    if root.is_symlink() or not root.is_dir():raise ValueError('evidence root must be a directory')
    root=root.resolve();seen=set();serials=set();total=0;records=[]
    for c in components:
        if not isinstance(c,dict):raise ValueError('invalid component')
        cid=c.get('id');supplier=c.get('supplier');serial=c.get('serial');part=c.get('part')
        if not all(isinstance(x,str) and x.strip() and len(x)<=256 for x in (cid,supplier,serial,part)):raise ValueError('component requires id, supplier, serial, part')
        if cid in seen:raise ValueError('duplicate component id')
        seen.add(cid);issues=[];out=[];k=(supplier.casefold(),serial.casefold())
        if k in serials:issues.append('duplicate supplier/serial record')
        serials.add(k);evidence=c.get('evidence',[])
        if not isinstance(evidence,list) or len(evidence)>20:raise ValueError('invalid evidence list')
        verified=set()
        for e in evidence:
            if not isinstance(e,dict):raise ValueError('invalid evidence record')
            kind=e.get('kind');path=e.get('path');expected=e.get('sha256')
            if not isinstance(kind,str) or not kind.strip() or not isinstance(expected,str) or not re.fullmatch(r'[a-fA-F0-9]{64}',expected):raise ValueError('invalid evidence kind or SHA-256')
            p=safe_path(root,path)
            if not p.is_file():status='MISSING'
            else:
                size=p.stat().st_size
                if size>FILE_LIMIT or total+size>TOTAL_LIMIT:raise ValueError('evidence size budget exceeded')
                h=hashlib.sha256();n=0
                with p.open('rb') as f:
                    for chunk in iter(lambda:f.read(65536),b''):
                        n+=len(chunk)
                        if n>FILE_LIMIT or total+n>TOTAL_LIMIT:raise ValueError('evidence size budget exceeded')
                        h.update(chunk)
                total+=n;status='MATCH' if h.hexdigest()==expected.lower() else 'HASH_MISMATCH'
            if status=='MATCH':verified.add(kind)
            else:issues.append(f'{kind}: {status}')
            out.append({'kind':kind,'path':path,'status':status})
        for kind in REQUIRED:
            if kind not in verified:issues.append('no verified '+kind+' evidence')
        records.append({'id':cid,'status':'REVIEW' if issues else 'RECORD_MATCH','issues':issues,'evidence':out})
    return {'components':records,'review_count':sum(x['status']=='REVIEW' for x in records),'scope':'declared traceability records and evidence hashes only; no supplier or component authenticity certification'}

def main(argv=None):
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Read-only hardware supplier evidence review');p.add_argument('manifest',type=pathlib.Path);p.add_argument('evidence_root',type=pathlib.Path);a=p.parse_args(argv)
    try:r=review(parse(a.manifest),a.evidence_root);print(json.dumps(r,sort_keys=True));return 1 if r['review_count'] else 0
    except (ValueError,OSError,RecursionError) as e:print(json.dumps({'status':'ERROR','error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
