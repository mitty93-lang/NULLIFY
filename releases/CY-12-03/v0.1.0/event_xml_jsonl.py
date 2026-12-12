# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Convert local Windows event XML exports to newline-delimited JSON."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
from xml.etree.ElementTree import TreeBuilder
from xml.parsers import expat

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
EVENT_NS = "http://schemas.microsoft.com/win/2004/08/events/event"
CHUNK = 64 * 1024
MAX_RECORD = 4 * 1024 * 1024
MAX_NODES = 25000
MAX_DEPTH = 64


def local(name):
    return name.rsplit("}",1)[-1]


def event_tag(name, tag):
    return name in (tag, f"{{{EVENT_NS}}}{tag}")


def expanded(name):
    return "{"+name if "}" in name else name


def xml_node(node):
    result={"name":node.tag}
    if node.attrib:
        result["attributes"]=node.attrib
    if node.text is not None:
        result["text"]=node.text
    if node.tail is not None:
        result["tail"]=node.tail
    if len(node):
        result["children"]=[xml_node(n) for n in node]
    return result


def normalized(event):
    systems=[n for n in event if event_tag(n.tag,"System")]
    if len(systems)!=1:
        raise ValueError("each Event must contain exactly one System element")
    sys=systems[0]
    fields={}
    for n in sys:
        key=local(n.tag)
        if event_tag(n.tag,key) and key not in fields:
            fields[key]=n
    def value(key, attr=None):
        n=fields.get(key)
        if n is None:
            return None
        v=n.get(attr) if attr else n.text
        return v.strip() if v is not None else None
    def number(key):
        v=value(key)
        if v is None:
            return None
        if not v.isascii() or not v.isdecimal() or len(v)>20 or int(v)>=2**64:
            raise ValueError(f"invalid unsigned integer in System/{key}")
        return int(v)
    return {"schema":"nullify.windows-event.v1","provider":value("Provider","Name"),
            "event_id":number("EventID"),"record_id":number("EventRecordID"),
            "level":number("Level"),"timestamp":value("TimeCreated","SystemTime"),
            "channel":value("Channel"),"computer":value("Computer"),"system":xml_node(sys),
            "payload":[xml_node(n) for n in event if n is not sys]}


def convert(source, output):
    parser=expat.ParserCreate(namespace_separator="}")
    depth=0
    active=None
    start_depth=0
    chars=nodes=records=0

    def deny(*_):
        raise ValueError("DOCTYPE and external entities are not supported")

    def charge(n):
        nonlocal chars
        chars+=n
        if chars>MAX_RECORD:
            raise ValueError("event exceeds record size limit")

    def start(name, attrs):
        nonlocal depth,active,start_depth,chars,nodes
        depth+=1
        if depth>MAX_DEPTH:
            raise ValueError("XML exceeds nesting limit")
        tag=expanded(name)
        if depth==1 and not (event_tag(tag,"Events") or event_tag(tag,"Event")):
            raise ValueError("expected an Event or Events document")
        if active is None and (depth==1 and event_tag(tag,"Event") or depth==2):
            if not event_tag(tag,"Event"):
                raise ValueError("Events can contain only Event elements")
            active=TreeBuilder()
            start_depth=depth
            chars=nodes=0
        if active is not None:
            nodes+=1
            if nodes>MAX_NODES:
                raise ValueError("event exceeds element limit")
            charge(len(name)+sum(len(k)+len(v) for k,v in attrs.items()))
            active.start(tag,{expanded(k):v for k,v in attrs.items()})

    def data(text):
        if active is None:
            if text.strip():
                raise ValueError("text outside Event")
        else:
            charge(len(text))
            active.data(text)

    def end(name):
        nonlocal active,depth,records
        if active is not None:
            active.end(expanded(name))
            if depth==start_depth:
                row=normalized(active.close())
                output.write(json.dumps(row,ensure_ascii=True,separators=(",",":"))+"\n")
                records+=1
                active=None
        depth-=1

    parser.StartDoctypeDeclHandler=deny
    parser.ExternalEntityRefHandler=deny
    parser.StartElementHandler=start
    parser.EndElementHandler=end
    parser.CharacterDataHandler=data
    while chunk:=source.read(CHUNK):
        parser.Parse(chunk,False)
    parser.Parse(b"",True)
    return records


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("xml",type=Path)
    ap.add_argument("--output",type=Path,help="publish to a new JSONL file only after complete validation")
    args=ap.parse_args(argv)
    tmp=None
    try:
        if not args.xml.is_file():
            raise ValueError("input must be a regular XML file")
        with args.xml.open("rb") as source:
            if args.output is None:
                count=convert(source,sys.stdout)
                sys.stdout.flush()
            else:
                with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",newline="\n",
                        dir=args.output.absolute().parent,prefix=".nullify-",delete=False) as output:
                    tmp=Path(output.name)
                    count=convert(source,output)
                os.link(tmp,args.output)
        print(f"Converted {count} event(s).",file=sys.stderr)
        return 0
    except (OSError,ValueError,expat.ExpatError) as exc:
        print(f"conversion failed: {exc}",file=sys.stderr)
        return 2
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


if __name__=="__main__":
    sys.exit(main())
