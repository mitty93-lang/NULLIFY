# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Convert local RFC 5424 syslog records to an OpenTelemetry logs JSON envelope."""
import argparse
from collections import defaultdict
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
SCOPENAME="synthicsoft.nullify.signalferry"
HEADER=re.compile(r"<(0|[1-9][0-9]{0,2})>1 ([^ ]+) ([^ ]+) ([^ ]+) ([^ ]+) ([^ ]+) (.*)")
STAMP=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})")
SD_NAME=re.compile(r'[!-~]{1,32}',re.ASCII)
SEVERITY=((24,"EMERGENCY"),(23,"ALERT"),(22,"CRITICAL"),(17,"ERROR"),(13,"WARNING"),(10,"NOTICE"),(9,"INFORMATIONAL"),(5,"DEBUG"))
MAX_BYTES=32*1024*1024
MAX_LINE=65536
MAX_ROWS=20000
ZERO=datetime(1970,1,1,tzinfo=timezone.utc)

def require(cond,message):
    if not cond:
        raise ValueError(message)

def ns_timestamp(s):
    if s=="-":
        return None
    require(STAMP.fullmatch(s) is not None,"invalid RFC 5424 timestamp")
    if not s.endswith("Z"):
        require(int(s[-5:-3])<=23 and int(s[-2:])<=59,"invalid timestamp offset")
    try:
        when=datetime.fromisoformat(s.replace("Z","+00:00"))
        delta=when-ZERO
    except (ValueError,OverflowError):
        raise ValueError("invalid RFC 5424 timestamp") from None
    ns=(delta.days*86400+delta.seconds)*1_000_000_000+delta.microseconds*1000
    require(0<ns<2**64,"timestamp cannot be represented as a set OTLP uint64")
    return str(ns)

def sd_name(s):
    return bool(SD_NAME.fullmatch(s)) and all(c not in '=]"' for c in s)

def structured(raw):
    require(bool(raw),"structured data missing")
    if raw.startswith("-"):
        require(raw=="-" or raw.startswith("- "),"invalid NILVALUE delimiter")
        return {},raw[2:] if len(raw)>1 else None
    require(raw.startswith("["),"expected structured data or NILVALUE")
    result={}
    i=0
    while raw[i:i+1]=="[":
        lead=i+1
        i=lead
        while i<len(raw) and raw[i] not in " ]":
            i+=1
        sid=raw[lead:i]
        require(sd_name(sid) and sid not in result,"invalid or duplicate structured-data ID")
        params={}
        while raw[i:i+1]==" ":
            i+=1
            begin=i
            while i<len(raw) and raw[i] not in '= "]':
                i+=1
            key=raw[begin:i]
            require(sd_name(key) and key not in params and raw[i:i+2]=='="',"invalid or duplicate structured-data parameter")
            i+=2
            val=[]
            while i<len(raw) and raw[i]!='"':
                c=raw[i]
                if c=="\\" and raw[i+1:i+2] in ('"',"\\","]"):
                    val.append(raw[i+1]);i+=2
                else:
                    require(c!="]","unescaped bracket inside structured data")
                    val.append(c);i+=1
            require(raw[i:i+1]=='"',"unclosed structured-data value")
            params[key]="".join(val)
            i+=1
        require(raw[i:i+1]=="]","unclosed structured-data element")
        result[sid]=params
        i+=1
    require(i==len(raw) or raw[i]==" ","invalid message delimiter")
    return result,raw[i+1:] if i<len(raw) else None

def otlp_attr(key,value):
    if isinstance(value,int):
        typed={"intValue":str(value)}
    elif isinstance(value,dict):
        typed={"kvlistValue":{"values":[otlp_attr(k,v) for k,v in value.items()]}}
    else:
        typed={"stringValue":value}
    return {"key":key,"value":typed}

def parse(line):
    m=HEADER.fullmatch(line)
    require(m is not None,"invalid RFC 5424 header")
    pri_text,t,host,app,proc,msgid,rest=m.groups()
    pri=int(pri_text)
    require(pri<=191,"priority outside syslog range")
    for x,maxlen in ((host,255),(app,48),(proc,128),(msgid,32)):
        require(1<=len(x)<=maxlen and all(33<=ord(c)<=126 for c in x),"invalid syslog header field")
    when=ns_timestamp(t)
    s,body=structured(rest)
    n,sev=SEVERITY[pri%8]
    attrs=[otlp_attr("syslog.facility.code",pri//8),otlp_attr("syslog.severity.code",pri%8)]
    for k,v in (("syslog.app_name",app),("syslog.proc_id",proc),("syslog.msg_id",msgid)):
        if v!="-":
            attrs.append(otlp_attr(k,v))
    if s:
        attrs.append(otlp_attr("syslog.structured_data",s))
    out={"severityNumber":n,"severityText":sev,"attributes":attrs}
    if when is not None:
        out["timeUnixNano"]=when
    if body is not None:
        out["body"]={"stringValue":body.removeprefix("\ufeff")}
    return host,out

def convert(f,skip=False):
    resource=defaultdict(list)
    errors=[]
    byte_count=0; lines=0
    while raw:=f.readline(MAX_LINE+1):
        lines+=1;byte_count+=len(raw)
        require(lines<=MAX_ROWS and byte_count<=MAX_BYTES,"input exceeds row or total byte limit")
        # An overlong physical line is fatal even in skip mode; remaining bytes do not form a new record.
        require(len(raw)<=MAX_LINE,"input contains a line above 64 KiB")
        try:
            host,record=parse(raw.removesuffix(b"\n").removesuffix(b"\r").decode("utf-8"))
            resource[host].append(record)
        except (ValueError,UnicodeError) as exc:
            if not skip:
                raise ValueError(f"line {lines}: {exc}") from None
            errors.append({"line":lines,"reason":"invalid RFC 5424 or UTF-8"})
    require(lines>0,"no syslog records")
    result={"resourceLogs":[]}
    for host,recs in resource.items():
        result["resourceLogs"].append({"resource":{"attributes":[] if host=="-" else [otlp_attr("host.name",host)]},
                                       "scopeLogs":[{"scope":{"name":SCOPENAME,"version":"0.1.0"},"logRecords":recs}]})
    return result,errors

def read_regular(path):
    p=Path(path)
    require(stat.S_ISREG(p.lstat().st_mode),"expected a regular source export")
    fd=os.open(p,os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0)
               | getattr(os,"O_BINARY",0))
    f=os.fdopen(fd,"rb")
    if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
        f.close()
        raise ValueError("expected a regular source export")
    return f

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",help="export file, or - for stdin")
    p.add_argument("--on-error",choices=("reject","skip"),default="reject")
    a=p.parse_args(argv)
    try:
        if a.input=="-":
            out,errors=convert(sys.stdin.buffer,a.on_error=="skip")
        else:
            with read_regular(a.input) as f:
                out,errors=convert(f,a.on_error=="skip")
        print(json.dumps(out,ensure_ascii=True,sort_keys=True,separators=(",",":")))
        if errors:
            print(json.dumps({"skipped_records":len(errors),"first_errors":errors[:50]}),file=sys.stderr)
    except (OSError,ValueError) as e:
        p.exit(2,f"{e}\n")
    return 3 if errors else 0

if __name__=="__main__":
    raise SystemExit(main())
