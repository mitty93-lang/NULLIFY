# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Create role-specific cybersecurity curriculum and evidence packets from LMS exports."""
import argparse, csv, datetime as dt, json, re, sys
from pathlib import Path

ATTR = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
MAX = 24*1024*1024

def ident(s):
    if not isinstance(s,str) or not KEY.fullmatch(s):
        raise ValueError("invalid role, person, course, skill or version ID")
    return s

def day(s):
    if not isinstance(s,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",s):
        raise ValueError("dates must use YYYY-MM-DD")
    return dt.date.fromisoformat(s)

def limit(n, minimum, maximum):
    if type(n) is not int or not minimum<=n<=maximum:
        raise ValueError(f"expected integer {minimum} through {maximum}")
    return n

def no_dupes(pairs):
    x={}
    for k,v in pairs:
        if k in x: raise ValueError("repeated JSON field")
        x[k]=v
    return x

def read_policy(path):
    if not path.is_file() or path.stat().st_size>MAX:
        raise ValueError("policy is not a supported file")
    tree=json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=no_dupes)
    if not isinstance(tree,dict) or set(tree)!={"roles","courses"}: raise ValueError("expected roles and courses")
    courses=tree["courses"]; roles=tree["roles"]
    if not isinstance(courses,dict) or not courses or not isinstance(roles,dict) or not roles:
        raise ValueError("roles and courses must be nonempty objects")
    for c,o in courses.items():
        ident(c)
        if not isinstance(o,dict) or set(o)!={"version","skills","passing_score","valid_days","minutes"}:
            raise ValueError(f"invalid course record {c}")
        ident(o["version"])
        limit(o["passing_score"],0,100); limit(o["valid_days"],1,3650); limit(o["minutes"],1,525600)
        if not isinstance(o["skills"],list) or not o["skills"] or len(set(map(ident,o["skills"])))!=len(o["skills"]):
            raise ValueError(f"invalid skill IDs for {c}")
    for r,requirements in roles.items():
        ident(r)
        if (not isinstance(requirements,list) or not requirements or
            len(set(map(ident,requirements)))!=len(requirements) or set(requirements)-set(courses)):
            raise ValueError(f"invalid curriculum for {r}")
    return courses,roles

def rows(path, header):
    if not path.is_file() or path.stat().st_size>MAX:
        raise ValueError("CSV is not a supported file")
    with path.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.reader(f,strict=True)
        if next(reader,None)!=header: raise ValueError(f"wrong CSV header: {path.name}")
        for index,row in enumerate(reader,2):
            if len(row)!=len(header) or index>200001:
                raise ValueError(f"invalid CSV row width or CSV row limit: {path.name}:{index}")
            yield row

def report(policy, roster, transcript, as_of):
    courses,roles=read_policy(policy)
    subjects={}
    for person,role in rows(roster,["person_id","role_id"]):
        ident(person);ident(role)
        if role not in roles or role in subjects.get(person,set()):
            raise ValueError("unknown role or duplicate person-role")
        subjects.setdefault(person,set()).add(role)
    if not subjects: raise ValueError("roster is empty")
    evidence={}; matches=set(); ignored=0
    for p,c,v,date,score in rows(transcript,["person_id","course_id","version","completed_on","score"]):
        ident(p);ident(c);ident(v); when=day(date)
        if not re.fullmatch(r"0|[1-9][0-9]{0,2}",score): raise ValueError("invalid assessment score")
        result=limit(int(score),0,100)
        if p not in subjects or c not in courses or when>as_of:
            ignored+=1;continue
        key=(p,c,v,when,result)
        if key in matches: continue
        matches.add(key)
        evidence.setdefault((p,c),[]).append((when,result,v))
    people=[]; summary={}
    for p,assigned in sorted(subjects.items()):
        requirements=sorted({c for role in assigned for c in roles[role]})
        status={}; minutes=0
        for c in requirements:
            o=courses[c]
            all_rows=evidence.get((p,c),[])
            current=[(d,s) for d,s,v in all_rows if v==o["version"]]
            passed=[(d,s) for d,s in current if s>=o["passing_score"]]
            latest=max(passed or current,default=None)
            age=(as_of-latest[0]).days if latest else None
            if passed and age<o["valid_days"]: state="current"
            elif passed: state="renew"
            elif current: state="reassess"
            elif all_rows: state="update_version"
            else: state="assign"
            status[c]=dict(status=state,version=o["version"],skills=o["skills"],
                           evidence_date=latest[0].isoformat() if latest else None,
                           score=latest[1] if latest else None,
                           estimated_minutes=o["minutes"] if state!="current" else 0)
            minutes+=status[c]["estimated_minutes"]
        people.append(dict(person_id=p,roles=sorted(assigned),curriculum=status,next_actions=[c for c in requirements if status[c]["status"]!="current"],estimated_minutes=minutes))
        for r in assigned:
            rec=summary.setdefault(r,{"people":0,"fully_current":0,"course_requirements":0,"current_requirements":0})
            rec["people"]+=1
            complete=sum(status[c]["status"]=="current" for c in roles[r])
            rec["course_requirements"]+=len(roles[r])
            rec["current_requirements"]+=complete
            rec["fully_current"]+=complete==len(roles[r])
    return dict(schema_version=1,as_of=as_of.isoformat(),participants=people,roles=summary,ignored_transcript_rows=ignored)

def main():
    print(ATTR,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("policy","roster","transcript"): p.add_argument(name,type=Path)
    p.add_argument("--as-of",required=True)
    a=p.parse_args()
    try:
        r=report(a.policy,a.roster,a.transcript,day(a.as_of))
    except (ValueError, OSError, csv.Error, RecursionError) as e:
        p.exit(2,f"CourseWeave: {str(e)!r}\n")
    print(json.dumps(r,sort_keys=True,indent=2))

if __name__=="__main__": main()
