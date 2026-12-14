# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Combine endpoint, exported DMARC, and SQLite restore readiness checks."""
import argparse,json,re,subprocess,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def classification(code,valid_report,expected_hold):
    if code==0 and valid_report:return "passed"
    if code==expected_hold and valid_report:return "held"
    return "evidence_error"
def collect(a):
    here=Path(__file__).resolve().parent
    steps=[("endpoint","baseline_rollout.py",[a.endpoint],"ready",1),
           ("mail","mailpolicy.py",["--inventory",a.mail,"--require-clear"],None,3),
           ("recovery","restore_ledger.py",[a.restore,a.restore_plan],"passed",1)]
    out={}
    for lane,script,args,key,hold in steps:
        try:
            r=subprocess.run([sys.executable,"-I",str(here/script),*map(str,args)],capture_output=True,text=True,timeout=30)
            data=json.loads(r.stdout) if r.stdout else None
            good=(isinstance(data,dict) and (key is None or type(data.get(key)) is bool))
            if lane=="mail" and isinstance(data,list):good=bool(data)
            out[lane]=classification(r.returncode,good,hold)
        except (ValueError,OSError,subprocess.TimeoutExpired):
            out[lane]="evidence_error"
    return {"schema":"small-desk/v1","support_owner":a.owner,"lanes":out,"ready":set(out.values())=={"passed"}}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    for x in ("endpoint","mail","restore","restore-plan"):p.add_argument("--"+x,type=Path,required=True)
    p.add_argument("--owner",required=True);a=p.parse_args()
    print("Created by "+CREDIT,file=sys.stderr)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",a.owner):p.error("use an opaque support owner")
    result=collect(a);print(json.dumps(result,indent=2,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
