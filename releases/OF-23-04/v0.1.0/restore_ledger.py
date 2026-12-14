"""Verify SQLite integrity and expected table row counts on a standalone recovery copy."""
import argparse,json,re,sqlite3,sys
from pathlib import Path

def parse(raw):
    def distinct(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("duplicate table")
            d[k]=v
        return d
    rules=json.loads(raw,object_pairs_hook=distinct)
    if not isinstance(rules,dict) or not 1<=len(rules)<=256:raise ValueError("expected a table/count map")
    for k,v in rules.items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,62}",k) or k.lower().startswith("sqlite_") or type(v) is not int or v<0:
            raise ValueError("invalid table or expected count")
    return rules

def verify(db,rules):
    db=db.resolve(strict=True)
    if not db.is_file() or any(Path(str(db)+s).exists() for s in ("-wal","-shm","-journal")):
        raise ValueError("must be a standalone recovery file without sidecars")
    with db.open("rb") as f:
        if f.read(16)!=b"SQLite format 3\x00":raise ValueError("not a standalone SQLite file")
    con=sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        con.execute("PRAGMA trusted_schema=OFF")
        con.execute("PRAGMA query_only=ON")
        if con.execute("PRAGMA integrity_check(1)").fetchone()!=("ok",):raise ValueError("SQLite integrity check failed")
        tables={r[1] for r in con.execute("PRAGMA table_list") if r[0]=="main" and r[2]=="table"}
        rows=[]
        for k,v in sorted(rules.items()):
            count=con.execute('SELECT COUNT(*) FROM main."'+k+'"').fetchone()[0] if k in tables else None
            rows.append({"table":k,"expected":v,"observed":count,"status":"pass" if v==count else "missing" if count is None else "mismatch"})
        return {"sqlite_version":sqlite3.sqlite_version,"integrity":"ok","checks":rows,
                "passed":all(x["status"]=="pass" for x in rows)}
    finally:con.close()

def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    p.add_argument("database",type=Path);p.add_argument("plan",type=Path)
    a=p.parse_args()
    try:
        if sqlite3.sqlite_version_info<(3,37,0):raise ValueError("SQLite 3.37 or newer required")
        with a.plan.open("rb") as f: raw=f.read(65537)
        if len(raw)>65536:raise ValueError("oversized plan")
        report=verify(a.database,parse(raw))
        print(json.dumps(report,indent=2))
        return int(not report["passed"])
    except (OSError,sqlite3.Error,ValueError,RecursionError) as e:
        print("RestoreLedger: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
