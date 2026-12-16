# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys
from pathlib import Path
from datetime import date
def read(p):
 with Path(p).open("rb") as r:b=r.read(1000001)
 if len(b)>1000000:raise ValueError("input too large")
 def pairs(items):
  out={}
  for k,v in items:
   if k in out:raise ValueError("duplicate property")
   out[k]=v
  return out
 return json.loads(b,object_pairs_hook=pairs)
def label(s):
 if not isinstance(s,str) or not s or len(s)>180 or s!=s.strip() or any(ord(c)<32 for c in s):raise ValueError("invalid label")
 return s
def day(s):
 d=date.fromisoformat(s)
 if d.isoformat()!=s:raise ValueError("invalid date format")
 return d
def review(rules,briefs):
 if rules["schema"]!=1 or briefs["schema"]!=1:raise ValueError("unsupported schema")
 now=day(rules["as_of"]);topics={}
 for row in rules["watch"]:
  t=label(row["topic"]); maxage=row["max_age_days"]; minsrc=row["min_sources"]
  if t in topics or type(maxage)!=int or not 1<=maxage<=365 or type(minsrc)!=int or not 1<=minsrc<=20:raise ValueError("invalid watch rule")
  topics[t]=(label(row["owner"]),maxage,minsrc)
 if not topics:raise ValueError("no monitored topics")
 aliases={label(k):label(v) for k,v in rules["source_families"].items()}
 seen=set();result=[]
 for b in briefs["briefs"]:
  ident=label(b["id"]); topic=label(b["topic"]); observed=day(b["date"]);summary=label(b["summary"])
  if ident in seen or observed>now:raise ValueError("duplicate/future brief")
  seen.add(ident)
  if not isinstance(b["sources"],list):raise ValueError("sources must be a list")
  sources={label(s) for s in b["sources"]};groups={aliases[s] for s in sources if s in aliases}
  unclassified=sorted(sources-set(aliases))
  owner,age,required=topics.get(topic,(None,0,0))
  notes=[]
  if owner is None:notes=["outside_watch"]
  else:
   if (now-observed).days>age:notes.append("stale")
   if len(groups)<required:notes.append("needs_independent_corroboration")
   if unclassified:notes.append("unclassified_source")
  result.append(dict(id=ident,topic=topic,summary=summary,owner=owner,source_families=sorted(groups),unclassified_sources=unclassified,disposition="not_routed" if owner is None else "hold" if notes else "analyst_review",findings=notes))
 return dict(briefs=sorted(result,key=lambda x:(x["topic"],x["id"])),held=sum(x["disposition"]=="hold" for x in result))
def main():
 p=argparse.ArgumentParser();p.add_argument("watch");p.add_argument("briefs");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.watch),read(a.briefs))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid brief inputs:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["held"]>0)
if __name__=="__main__":sys.exit(main())
