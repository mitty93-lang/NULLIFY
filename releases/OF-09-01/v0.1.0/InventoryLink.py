# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,csv,hashlib,io,json,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def read(path):
 with Path(path).open("rb") as h: b=h.read(5000001)
 if len(b)>5000000: raise ValueError("input too large")
 def pairs(items):
  d={}
  for k,v in items:
   if k in d: raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs),hashlib.sha256(b).hexdigest()
def label(v):
 if not isinstance(v,str) or not v or len(v)>512 or v.strip()!=v or any(ord(c)<32 or ord(c)==127 for c in v): raise ValueError("invalid label")
 return v
def normalize(d):
 if d["format"]!="inventory-link/1": raise ValueError("wrong inventory format")
 release=label(d["release"]); rows={}
 if not isinstance(d["components"],list) or len(d["components"])>50000: raise ValueError("invalid component list")
 for r in d["components"]:
  k=label(r["id"]); version=label(r["version"])
  if k in rows: raise ValueError("duplicate component ID")
  rows[k]=version
 return release,rows
def run(a):
 prior,ph=read(a.prior);current,ch=read(a.current);rules,rh=read(a.rules)
 prev,p=normalize(prior);target,c=normalize(current)
 if rules["format"]!="inventory-link-policy/1" or rules["prior_release"]!=prev or rules["current_release"]!=target or prev==target: raise ValueError("release mapping mismatch")
 if not isinstance(rules["owners"],dict) or not isinstance(rules["planned_removals"],list): raise ValueError("invalid ownership policy")
 owners={label(k):label(v) for k,v in rules["owners"].items()}
 removals=set(map(label,rules["planned_removals"]))
 rows=[]
 for k in sorted(set(p)|set(c)):
  old,new=p.get(k),c.get(k)
  state=("added" if old is None else "removed" if new is None else "changed" if old!=new else "unchanged")
  flags=[]
  if k not in owners: flags.append("unassigned")
  if state=="removed" and k not in removals: flags.append("unplanned_removal")
  if state!="removed" and k in removals: flags.append("removal_not_observed")
  rows.append(dict(component=k,prior=old,current=new,owner=owners.get(k),state=state,findings=flags))
 for k in sorted(removals-(set(p)|set(c))): rows.append(dict(component=k,prior=None,current=None,owner=owners.get(k),state="absent",findings=["unknown_planned_removal"]))
 hold=not c or any(x["findings"] for x in rows)
 if a.csv:
  out=io.StringIO(); fields=["component","prior","current","owner","state","findings"]
  w=csv.DictWriter(out,fields,lineterminator="\n");w.writeheader()
  def safe(v):
   return "'"+v if isinstance(v,str) and v.startswith(("=","+","-","@")) else v
  for r in rows: w.writerow({k:safe(";".join(v) if isinstance(v,list) else v) for k,v in r.items()})
  sys.stdout.write(out.getvalue())
 else:
  print(json.dumps(dict(decision="hold" if hold else "ready",prior_release=prev,current_release=target,sha256=dict(prior=ph,current=ch,rules=rh),inventory_empty=not c,components=rows),sort_keys=True,indent=2))
 return int(hold)
def main():
 p=argparse.ArgumentParser();p.add_argument("prior");p.add_argument("current");p.add_argument("rules");p.add_argument("--csv",action="store_true")
 a=p.parse_args();print(CREDIT,file=sys.stderr)
 try: return run(a)
 except (OSError,ValueError,KeyError,TypeError) as e: print("Invalid inventory:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
