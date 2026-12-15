"""NULLIFY portfolio: local defensive evidence. Architect: Adam Joseph Rivers."""
import argparse
import datetime as dt
import hashlib
import html
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

HERE=Path(__file__).resolve().parent
EXPECTED={
  "vendor/fim/integrity.py": "74749058fa9d0bd392e8f7e1e853bc30bb4234d3",
  "vendor/fim/LICENSE": "2b2c1c749a61af4c4f1219643cddf56acdf93850",
  "vendor/fim/NOTICE": "85d4defb0ae7e9205881533f49be6aefffe2ef15",
  "vendor/assessment/tool.py": "5ff77d0d24fa5d20e0c7753de2d733eaad6dab77",
  "vendor/assessment/LICENSE": "2b2c1c749a61af4c4f1219643cddf56acdf93850",
  "vendor/assessment/NOTICE": "9d9a953ffb6293169f05c834a997df122f1ce2de",
  "vendor/sarif/tool.py": "bf7f4e42aa59fe24d54fefcca8122a955f915919",
  "vendor/sarif/LICENSE": "2b2c1c749a61af4c4f1219643cddf56acdf93850",
  "vendor/sarif/NOTICE": "9d9a953ffb6293169f05c834a997df122f1ce2de",
  "vendor/contracts/contractdiff.py": "4dfdb5eac9981b238b543c5f49131b3d0214c704",
  "vendor/contracts/LICENSE": "d7957e796b2d14a254aad7bc302babebe6be8646",
  "vendor/contracts/NOTICE": "b657745d30d13177ab56b5e872ce4bd26f02fdb4",
  "vendor/clock/driftgate.py": "90e5cc169c680a7fe7f7176955b091e490f020d5",
  "vendor/clock/LICENSE": "d7957e796b2d14a254aad7bc302babebe6be8646",
  "vendor/clock/NOTICE": "474b9b287205fefb20f3435fc3796be378c08605"
}
MODULES={
  "fim": "vendor/fim/integrity.py",
  "assessment": "vendor/assessment/tool.py",
  "sarif": "vendor/sarif/tool.py",
  "contracts": "vendor/contracts/contractdiff.py",
  "clock": "vendor/clock/driftgate.py"
}
IDS=("av","rt","pua","tamper","fw.Domain","fw.Private","fw.Public")
LABELS={"assessment":"SENTINEL control assessment","fim":"NULLIFY file integrity",
        "sarif":"SENTINEL SARIF merger","contracts":"DeepThan0sSnap ContractDiff",
        "clock":"TheRiversEra DriftGate"}
def digest(b):
    return hashlib.sha1(("blob %d\0"%len(b)).encode("ascii")+b).hexdigest()
def read(p,cap=262144):
    p=Path(p)
    if str(p).startswith(("\\\\","//")):
        raise ValueError("local paths only")
    s=p.lstat()
    if not stat.S_ISREG(s.st_mode) or getattr(s,"st_file_attributes",0)&1024:
        raise ValueError("regular, nonredirected file required")
    if s.st_size>cap:
        raise ValueError("size limit")
    with p.open("rb") as f:
        b=f.read(cap+1)
    if len(b)>cap: raise ValueError("size limit")
    return b
def unique(pairs):
    r={}
    for k,v in pairs:
        if k in r: raise ValueError("duplicate JSON key")
        r[k]=v
    return r
def bad(_):
    raise ValueError("non-finite constant")
def decode(b):
    return json.loads(b.decode("utf-8-sig"),object_pairs_hook=unique,parse_constant=bad)
def modules():
    for f,h in EXPECTED.items():
        if digest(read(HERE/f))!=h: raise ValueError("upstream byte mismatch: "+f)
    result={}
    for k,f in MODULES.items():
        spec=importlib.util.spec_from_file_location("suarl_"+k,HERE/f)
        m=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        result[k]=m
    return result
def row(k,status,summary,**detail):
    return dict(id=k,label=LABELS[k],status=status,summary=summary,detail=detail)
def assessment(state,m,now):
    if state["schema"]!="nullify.suarlhome.state.v1": raise ValueError("schema")
    stamp=dt.datetime.fromisoformat(state["utc"].replace("Z","+00:00"))
    if stamp.tzinfo is None or not -5<=(now-stamp).total_seconds()<=900:
        raise ValueError("stale or invalid monitor evidence")
    obs={};seen=set()
    checks=state["protection"]["checks"]
    if not isinstance(checks,list) or len(checks)>32: raise ValueError("checks")
    for c in checks:
        k=c["id"];s=c["status"]
        if k not in IDS or k in seen or s not in ("on","off","unknown"):
            raise ValueError("invalid control")
        seen.add(k)
        if s!="unknown": obs[k]=(s=="on")
    r=m["assessment"].evaluate([dict(id=k,evidence=k,op="eq",expected=True) for k in IDS],obs)
    return row("assessment","pass" if r["passed"] else "review","Current monitor observations evaluated.",counts=r["counts"],findings=r["findings"])
def fim(data,m):
    r=m["fim"].compare(decode(data[0]),decode(data[1]))
    return row("fim","pass" if r["status"]=="MATCH" else "review",r["status"],
               **{k:len(r[k]) for k in ("added","missing","changed","skipped","baseline_skipped")})
def sarif(data,m):
    r=m["sarif"].combine(data)
    return row("sarif","review" if r["finding_groups"] else "observed","Imported assessment findings, not live scans.",findings=r["finding_groups"],results=r["imported_results"],sources=len(r["source_sha256"]),severity_conflicts=sum(x["severity_conflict"] for x in r["findings"]))
def contracts(data,m):
    r=m["contracts"].compare(decode(data[0]),decode(data[1]))
    return row("contracts","pass" if r["accepts_all_old_arguments"] and r["accepts_all_new_arguments"] else "review","Bidirectional compatibility comparison.",**r)
def clock(data,m):
    with tempfile.TemporaryDirectory(prefix="suarl-clock-") as d:
        p=Path(d)/"pairs.csv";p.write_bytes(data[0])
        groups,h=m["clock"].parse(str(p))
        if len(groups)>20 or sum(len(v) for v in groups.values())>1000:
            raise ValueError("clock sample limit")
        reports=[m["clock"].fit_segment(v,.0001,1000,.25) for v in groups.values()]
    review=sum(r["status"]=="review" for r in reports)
    return row("clock","review" if review else "pass","Offline calibration evidence only.",segments=len(reports),review_segments=review,input_sha256=h)
ERRORS=(ValueError,OSError,TypeError,KeyError,AttributeError,OverflowError,RecursionError)
def evaluate(state,base,m,now):
    try: first=assessment(state,m,now)
    except ERRORS: first=row("assessment","unknown","Missing, stale or invalid monitor evidence.")
    results=[first]
    for k,names,fn in (
        ("fim",("fim-baseline.json","fim-current.json"),fim),
        ("sarif",("source-a.sarif","source-b.sarif"),sarif),
        ("contracts",("old-contract.json","new-contract.json"),contracts),
        ("clock",("clock-pairs.csv",),clock)):
        try:
            paths=[base/n for n in names] if base else []
            present=[p.exists() or p.is_symlink() for p in paths]
            if not any(present):
                results.append(row(k,"not-configured","No supplied evidence."));continue
            if not all(present): raise ValueError("missing evidence pair")
            results.append(fn([read(p) for p in paths],m))
        except ERRORS as e:
            results.append(row(k,"unknown","Incomplete or rejected evidence.",error=type(e).__name__))
    return dict(schema="nullify.suarlhome.portfolio.v1",version="0.4.0",utc=now.isoformat(),monitor_utc=state.get("utc") if isinstance(state,dict) else None,components=results)
def atomic(p,text):
    fd,name=tempfile.mkstemp(dir=p.parent,prefix=".portfolio-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f: f.write(text)
        os.replace(name,p)
    finally:
        if os.path.exists(name): os.unlink(name)
def render(r):
    e=lambda x:html.escape(str(x),quote=True)
    rows="".join("<article><h2>"+e(v["label"])+"</h2><b>"+e(v["status"])+"</b><p>"+e(v["summary"])+"</p><details><summary>Advanced evidence</summary><pre>"+e(json.dumps(v["detail"],indent=2))+"</pre></details></article>" for v in r["components"])
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';script-src 'unsafe-inline';base-uri 'none';form-action 'none'"><title>NULLIFY integrated evidence</title><style>body{background:#0b1422;color:#eaf1f8;font:16px/1.5 system-ui;margin:0}main{max-width:960px;margin:auto;padding:24px}a,b{color:#64d8d0}article{background:#152438;border:1px solid #33475d;border-radius:12px;margin:14px 0;padding:16px}h2{font-size:19px;margin:0 0 8px}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style></head><body><main><a href="dashboard.html">Home Defense dashboard</a><h1>Integrated defensive evidence</h1><p>Adam Joseph Rivers — Synthicsoft Labs LLC</p><p>Report UTC: """+e(r["utc"])+"""</p><p>Only the current monitor assessment uses monitor observations. Optional imported evidence is not live monitoring or security certification.</p>"""+rows+"""</main><script>setTimeout(()=>location.reload(),30000)</script></body></html>"""
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--state",type=Path,required=True)
    a.add_argument("--output-dir",type=Path,required=True)
    a.add_argument("--evidence-dir",type=Path)
    o=a.parse_args()
    try:
        m=modules()
        s=decode(read(o.state,8388608))
        for p in (o.output_dir,o.evidence_dir):
            if p is not None and (str(p).startswith(("\\\\","//")) or not p.is_dir() or p.is_symlink() or getattr(p.lstat(),"st_file_attributes",0)&1024):
                raise ValueError("local, nonredirected directory required")
        r=evaluate(s,o.evidence_dir,m,dt.datetime.now(dt.timezone.utc))
        atomic(o.output_dir/"portfolio.json",json.dumps(r,indent=2,allow_nan=False))
        atomic(o.output_dir/"portfolio.html",render(r))
        return 0
    except ERRORS as e:
        print("Portfolio unavailable: "+type(e).__name__,file=sys.stderr)
        return 2
if __name__=="__main__":
    sys.exit(main())
