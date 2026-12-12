# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Apply bounded sliding-window detection rules to an ordered local JSONL export."""
import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict,deque
from datetime import datetime,timedelta
from pathlib import Path

CREDIT="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}")
UTC=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
MAX_LINE=65536
MAX_RULES=128
MAX_BYTES=32*1024*1024
MAX_EVENTS=50_000
MAX_BUFFERED=250_000
MAX_ALERTS=100_000
MAX_ALERT_REFERENCES=250_000


def unique(items):
    m={}
    for k,v in items:
        if k in m: raise ValueError("duplicate JSON key")
        m[k]=v
    return m


def invalid(_): raise ValueError("non-finite JSON number")


def decode(raw):
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=invalid)


def atom(x):
    if not isinstance(x,str) or not ID.fullmatch(x):raise ValueError("invalid identifier")
    return x


def timestamp(x):
    if not isinstance(x,str) or not UTC.fullmatch(x):raise ValueError("expected UTC timestamp ending in Z")
    return datetime.fromisoformat(x[:-1]+"+00:00")


def scalar(x):
    if type(x) is int and -(2**53)<x<2**53:return x
    if type(x) is bool:return x
    if (isinstance(x,str) and 0<len(x)<=256 and
        not any(ord(c)<32 or ord(c)==127 or 0xd800<=ord(c)<=0xdfff for c in x)):return x
    raise ValueError("invalid comparison or group value")


def tag(x): return (type(x).__name__,x)


def rules(value):
    if not isinstance(value,list) or not 1<=len(value)<=MAX_RULES:raise ValueError("expected 1–128 rules")
    out=[];ids=set()
    for raw in value:
        if not isinstance(raw,dict) or raw.keys()!={"id","field","equals","group_by","threshold","window_seconds","severity"}:
            raise ValueError("invalid rule shape")
        ident,field,group=(atom(raw[k]) for k in ("id","field","group_by"))
        threshold,seconds,level=(raw[k] for k in ("threshold","window_seconds","severity"))
        if (ident in ids or type(threshold) is not int or not 1<=threshold<=5000
                or type(seconds) is not int or not 1<=seconds<=86400
                or level not in ("info","low","medium","high")):
            raise ValueError("duplicate ID or invalid rule settings")
        ids.add(ident)
        out.append((ident,field,tag(scalar(raw["equals"])),group,threshold,timedelta(seconds=seconds),level))
    return sorted(out)


def regular(path):
    if not path.is_file():raise ValueError("input must be a regular file")
    return path


def read_rules(path):
    with regular(path).open("rb") as f:raw=f.read(MAX_LINE+1)
    if len(raw)>MAX_LINE:raise ValueError("rules exceed 64 KiB")
    return rules(decode(raw))


def events(path):
    total=0
    with regular(path).open("rb") as f:
        while raw:=f.readline(MAX_LINE+1):
            total+=len(raw)
            if len(raw)>MAX_LINE or total>MAX_BYTES:raise ValueError("event input limit exceeded")
            if raw.strip():yield decode(raw)


def run(rule_set,event_set):
    index=defaultdict(list)
    for r in rule_set:index[r[1]].append(r)
    state={}; seen=set();last=None;alerts=[];total_buffered=0;alert_references=0
    for ev in event_set:
        if not isinstance(ev,dict) or not isinstance(ev.get("fields"),dict):
            raise ValueError("expected event id, ts and fields")
        ident=atom(ev.get("id")); now=timestamp(ev.get("ts"))
        if ident in seen or len(seen)>=MAX_EVENTS or (last is not None and now<last):
            raise ValueError("duplicate event ID, unsorted timestamps, or event limit exceeded")
        last=now;seen.add(ident)
        fields=ev["fields"]
        for field,active in index.items():
            if field not in fields:continue
            compare=tag(scalar(fields[field]))
            for rid,_,expect,group,count,window,level in active:
                if compare!=expect or group not in fields:continue
                v=tag(scalar(fields[group]));key=(rid,v)
                if key not in state:
                    if len(state)>=MAX_BUFFERED:raise ValueError("too many detector group states")
                    state[key]=deque()
                q=state[key]
                while q and now-q[0][0]>window:
                    q.popleft();total_buffered-=1
                before=len(q)
                if total_buffered>=MAX_BUFFERED:raise ValueError("too many buffered matching events")
                q.append((now,ident));total_buffered+=1
                if before==count-1:
                    alert_references+=len(q)
                    if len(alerts)>=MAX_ALERTS or alert_references>MAX_ALERT_REFERENCES:raise ValueError("alert output limit exceeded")
                    scope=hashlib.sha256(json.dumps(v,ensure_ascii=True,separators=(",",":")).encode()).hexdigest()
                    alerts.append({"rule":rid,"severity":level,"group_sha256":scope,"time":ev["ts"],
                                  "trigger_event":ident,"matching_events":[i for _,i in q]})
    return sorted(alerts,key=lambda a:(timestamp(a["time"]),a["rule"],a["trigger_event"]))


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rules",type=Path);p.add_argument("events",type=Path)
    a=p.parse_args()
    try:alerts=run(read_rules(a.rules),events(a.events))
    except (OSError,ValueError,RecursionError) as e:
        print("event window:",e,file=sys.stderr);return 2
    for alert in alerts:print(json.dumps(alert,sort_keys=True))
    return 0


if __name__=="__main__":
    sys.exit(main())
