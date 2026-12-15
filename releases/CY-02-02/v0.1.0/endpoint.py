# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse, hashlib, hmac, json, re, sys
from datetime import datetime,timedelta
from pathlib import Path

RULES={"defender_service":"Review Defender health and approved management policy","defender_antivirus":"Review which authorized antivirus provider is active","defender_realtime":"Have the endpoint owner review real-time protection settings and competing providers"}
for profile in ("Domain","Private","Public"):
    RULES[profile+"_enabled"]="Review applicable Windows Firewall policy for "+profile
    RULES[profile+"_inbound"]="Review default inbound action and retain documented approved exceptions for "+profile

def shape(x,fields):
    if not isinstance(x,dict) or set(x)!=set(fields.split()):raise ValueError("unexpected fields")
def opaque(x):
    if not isinstance(x,str) or not re.fullmatch("[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def stamp(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",x):raise ValueError("required UTC minute")
    return datetime.fromisoformat(x[:-1]+"+00:00")
def read(p,pin=None):
    with p.open("rb") as f:b=f.read(1048577)
    if len(b)>1048576:raise ValueError("input exceeds 1 MiB")
    if pin is not None and not hmac.compare_digest(hashlib.sha256(b).hexdigest(),pin):raise ValueError("baseline pin mismatch")
    def pairs(p):
        d=dict(p)
        if len(d)!=len(p):raise ValueError("duplicate field")
        return d
    return json.loads(b.decode("utf-8-sig"),object_pairs_hook=pairs)
def proof(x,host,capture,t,now,age):
    shape(x,"host capture recorded data")
    th=stamp(x["recorded"]);opaque(x["host"]);opaque(x["capture"])
    if x["host"]!=host:return "wrong_host"
    if x["capture"]!=capture:return "wrong_capture"
    if th>t or th>now:return "future"
    if now-th>age or t-th>timedelta(minutes=15):return "stale"
    return None
def report(b,s,now):
    shape(b,"schema host authority max_minutes expires")
    shape(s,"schema host capture recorded defender firewall")
    if b["schema"]!="endpoint.baseline/v1" or s["schema"]!="endpoint.capture/v1":raise ValueError("unsupported version")
    host=opaque(b["host"]);opaque(b["authority"]); who=opaque(s["host"]);capture=opaque(s["capture"]);t=stamp(s["recorded"])
    n=b["max_minutes"]
    if type(n) is not int or not 1<=n<=10080:raise ValueError("invalid freshness")
    age=timedelta(minutes=n)
    result={}
    for family in ("defender","firewall"):
        q=s[family]; keys=[k for k in RULES if k.startswith("defender")== (family=="defender")]
        reason=("wrong_host" if who!=host else "baseline_expired" if stamp(b["expires"])<=now else "future" if t>now else "stale" if now-t>age else "missing" if q is None else proof(q,host,capture,t,now,age))
        if reason:
            result.update({k:reason for k in keys});continue
        v=q["data"]
        if family=="defender":
            shape(v,"AMServiceEnabled AntivirusEnabled RealTimeProtectionEnabled DisableRealtimeMonitoring")
            if any(x is not None and type(x) is not bool for x in v.values()):raise ValueError("Defender values must be boolean or null")
            for key,col in (("defender_service","AMServiceEnabled"),("defender_antivirus","AntivirusEnabled"),("defender_realtime","RealTimeProtectionEnabled")):
                val=v[col]; result[key]="missing" if val is None else "pass" if val else "fail"
            runtime=v["RealTimeProtectionEnabled"]; intent=v["DisableRealtimeMonitoring"]
            if runtime is not None and intent is not None and runtime==intent:result["defender_realtime"]="conflict"
            elif runtime is True and intent is None:result["defender_realtime"]="missing_intent"
        else:
            if not isinstance(v,list) or len(v)>3:raise ValueError("invalid firewall profile list")
            seen=set();result.update({k:"missing" for k in keys})
            for row in v:
                shape(row,"Name Enabled DefaultInboundAction PolicyStore")
                name=row["Name"]
                if name not in ("Domain","Private","Public") or name in seen:raise ValueError("invalid or duplicate profile")
                seen.add(name);enabled=row["Enabled"]; action=row["DefaultInboundAction"]
                if enabled is not None and type(enabled) is not bool:raise ValueError("Enabled must be boolean or null")
                if action not in (None,"Allow","Block","NotConfigured"):raise ValueError("unknown inbound action")
                if row["PolicyStore"]!="ActiveStore":result[name+"_enabled"]=result[name+"_inbound"]="non_effective_policy"
                else:
                    result[name+"_enabled"]="missing" if enabled is None else "pass" if enabled else "fail"
                    result[name+"_inbound"]="missing" if action in (None,"NotConfigured") else "pass" if action=="Block" else "fail"
    return dict(host=host,capture=capture,recorded=s["recorded"],ready=all(v=="pass" for v in result.values()),controls=[dict(control=k,status=v,priority="high" if v in ("conflict","fail") else "review" if v!="pass" else None,action=RULES[k] if v in ("conflict","fail") else "Obtain a current bound export of effective policy" if v!="pass" else None) for k,v in sorted(result.items())])
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description="Assess offline Windows endpoint evidence");p.add_argument("baseline",type=Path);p.add_argument("capture",type=Path);p.add_argument("--recheck",type=Path);p.add_argument("--baseline-sha256",required=True);p.add_argument("--as-of",required=True);a=p.parse_args()
    try:
        now=stamp(a.as_of);b=read(a.baseline,a.baseline_sha256);s=read(a.capture);old=report(b,s,now);result=dict(initial=old,ready=old["ready"])
        if a.recheck:
            newer=read(a.recheck)
            shape(newer,"schema host capture recorded defender firewall")
            if newer.get("host")!=s["host"] or newer.get("capture")==s["capture"] or stamp(newer.get("recorded"))<=stamp(s["recorded"]):raise ValueError("recheck requires a newer distinct same-host capture")
            current=report(b,newer,now);before={x["control"]:x["status"] for x in old["controls"]}
            result.update(recheck=current,ready=current["ready"],resolved=[x["control"] for x in current["controls"] if x["status"]=="pass" and before[x["control"]]!="pass"])
    except (ValueError,OSError,RecursionError,OverflowError) as e:
        print("Rejected:",str(e),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
