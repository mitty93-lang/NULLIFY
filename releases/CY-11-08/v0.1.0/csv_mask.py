# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Mask or consistently pseudonymize selected local CSV columns."""
import argparse,csv,hmac,json,os,sys,tempfile
from pathlib import Path

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"


def token(key,scope,column,value):
    names=json.dumps([scope,column,value],ensure_ascii=False,separators=(",",":")).encode("utf-8")
    return "t1_"+hmac.digest(key,b"NULLIFY-CY-11-08\0"+names,"sha256").hex()


def transform(source,output,selected,key=None,scope=None):
    rows=csv.reader(source,strict=True)
    fields=next(rows,[])
    if not fields or any(not f.strip() for f in fields) or len(fields)!=len(set(fields)):
        raise ValueError("CSV needs nonempty unique column headers")
    if not selected or len(selected)!=len(set(selected)):
        raise ValueError("select distinct column names")
    missing=[name for name in selected if name not in fields]
    if missing:
        raise ValueError("selected columns absent from the CSV")
    indices=[fields.index(name) for name in selected]
    if key is not None and (len(key)!=32 or not scope or len(scope)>128):
        raise ValueError("token mode requires a 32-byte key and a scope of 1–128 characters")
    writer=csv.writer(output,lineterminator="\r\n")
    writer.writerow(fields)
    row_count=0
    for row in rows:
        if len(row)!=len(fields):raise ValueError(f"field count mismatch on CSV line {rows.line_num}")
        for i in indices:
            if row[i]!="":
                row[i]="[MASKED]" if key is None else token(key,scope,fields[i],row[i])
        writer.writerow(row)
        row_count+=1
    return row_count


def key_from_file(path):
    if not path.is_file():raise ValueError("key file must be a regular file")
    with path.open("rb") as f:data=f.read(33)
    if len(data)!=32:raise ValueError("key file must contain exactly 32 raw bytes")
    return data


def main():
    print(CREDIT,file=sys.stderr);p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--column",action="append",required=True)
    p.add_argument("--mode",choices=("mask","token"),default="mask")
    p.add_argument("--key-file",type=Path);p.add_argument("--scope")
    a=p.parse_args();tmp=None
    try:
        if not a.input.is_file():raise ValueError("input must be a regular CSV file")
        if a.output.exists() or a.output.is_symlink():raise ValueError("output file already exists")
        if a.mode=="token" and (not a.key_file or not a.scope):raise ValueError("token mode requires --key-file and --scope")
        if a.mode=="mask" and (a.key_file or a.scope):raise ValueError("key and scope are only for token mode")
        key=key_from_file(a.key_file) if a.mode=="token" else None
        with a.input.open(encoding="utf-8-sig",newline="") as src:
            with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",newline="",dir=a.output.absolute().parent,prefix=".nullify-csv-",delete=False) as out:
                tmp=Path(out.name);n=transform(src,out,a.column,key,a.scope)
        os.link(tmp,a.output)
    except (OSError,ValueError,csv.Error) as e:
        print(f"CSV processing failed: {e}",file=sys.stderr);return 2
    finally:
        if tmp is not None:tmp.unlink(missing_ok=True)
    print(json.dumps({"rows":n,"columns":len(a.column),"mode":a.mode},sort_keys=True))
    return 0


if __name__=="__main__":sys.exit(main())
