# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import argparse,csv,json,pathlib,sys
ATTR='Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY'
FIELDS=('asset_id','kind','owner','criticality')

def load(p):
    if p.stat().st_size>8*1024*1024: raise ValueError('CSV exceeds 8 MiB')
    rows={}
    with p.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f,strict=True)
        if not r.fieldnames or len(set(r.fieldnames))!=len(r.fieldnames) or not set(FIELDS)<=set(r.fieldnames):raise ValueError('missing or duplicate headers')
        for row in r:
            if None in row or any(row.get(k) is None for k in FIELDS):raise ValueError('malformed row')
            item={k:row[k].strip() for k in FIELDS}
            key=item['asset_id']
            if not key or key in rows:raise ValueError('empty or duplicate asset ID')
            if len(rows)>=50000:raise ValueError('too many rows')
            rows[key]=item
    return rows

def review(old,new):
    added=sorted(new.keys()-old.keys());missing=sorted(old.keys()-new.keys());changed=[];incomplete=[]
    for k in sorted(new.keys()&old.keys()):
        fields=[f for f in FIELDS[1:] if old[k][f]!=new[k][f]]
        if fields:changed.append({'asset_id':k,'fields':fields})
    for k,v in sorted(new.items()):
        fields=[f for f in FIELDS[1:] if not v[f]]
        if fields:incomplete.append({'asset_id':k,'fields':fields})
    return {'added':added,'missing':missing,'changed':changed,'incomplete':incomplete,'current_count':len(new),'review_required':bool(added or missing or changed or incomplete)}

def main():
    print(ATTR,file=sys.stderr);p=argparse.ArgumentParser(description='Reconcile two local asset inventory CSVs');p.add_argument('baseline',type=pathlib.Path);p.add_argument('current',type=pathlib.Path);a=p.parse_args()
    try:r=review(load(a.baseline),load(a.current));print(json.dumps(r));return int(r['review_required'])
    except (OSError,ValueError,csv.Error) as e:print(json.dumps({'error':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
