# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as d,hashlib,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
LEVELS=('critical','high','medium','low','info')
def ts(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return d.datetime.fromisoformat(s)
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9_.:@/-]{1,200}',s):raise ValueError('invalid identifier')
 return s
def reconcile(doc,asof):
 now=ts(asof)
 if not isinstance(doc,dict) or set(doc)!={'findings','sla_days'}:raise ValueError('invalid input fields')
 sla=doc['sla_days'];rows=doc['findings']
 if not isinstance(sla,dict) or sla.keys()!=set(LEVELS) or any(type(x) is not int or not 0<=x<=3650 for x in sla.values()):raise ValueError('expected integral SLA days per severity')
 if not isinstance(rows,list) or len(rows)>100000:raise ValueError('invalid findings array')
 groups={};seen=set()
 for x in rows:
  if not isinstance(x,dict) or set(x)!={'source','id','asset','location','rule','severity','observed','state','owner'}:raise ValueError('invalid finding fields')
  origin=(ident(x['source']),ident(x['id']))
  if origin in seen:raise ValueError('duplicate source record')
  seen.add(origin)
  k=(ident(x['asset']),ident(x['location']),ident(x['rule']))
  if x['owner'] is not None:ident(x['owner'])
  severity=x['severity'];t=ts(x['observed'])
  if severity not in LEVELS or x['state'] not in ('open','closed') or t>now:raise ValueError('invalid severity, state or future observation')
  groups.setdefault(k,[]).append(x)
 out=[];summary=dict(open=0,closed=0,overdue=0,owner_conflicts=0)
 for k,records in groups.items():
  live=[x for x in records if x['state']=='open']
  base=live or records
  severity=min((x['severity'] for x in base),key=LEVELS.index)
  first=min(x['observed'] for x in base)
  due_date=ts(first)+d.timedelta(days=sla[severity]);due=due_date.isoformat().replace('+00:00','Z')
  owners=sorted({x['owner'] for x in base if x['owner'] is not None})
  overdue=bool(live) and due_date<now
  status='open' if live else 'closed'
  summary[status]+=1;summary['overdue']+=int(overdue);summary['owner_conflicts']+=int(bool(live) and len(owners)>1)
  out.append(dict(key=hashlib.sha256(json.dumps(k,separators=(',',':')).encode()).hexdigest(),asset=k[0],location=k[1],rule=k[2],severity=severity,due=due,first_observed=first,overdue=overdue,state=status,owners=owners,owner_conflict=bool(live) and len(owners)>1,owner_missing=bool(live) and not owners,sources=sorted([dict(source=x['source'],id=x['id'],state=x['state']) for x in records],key=lambda x:(x['source'],x['id']))))
 out.sort(key=lambda x:(x['state']!='open',not x['overdue'],LEVELS.index(x['severity']),x['due'],x['key']))
 return dict(as_of=asof,summary=summary,queue=out)
def parse(raw):
 def pairs(items):
  result={}
  for k,v in items:
   if k in result:raise ValueError('duplicate JSON key')
   result[k]=v
  return result
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Merge exported findings into an offline remediation queue');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-overdue',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(24000001)
  if len(raw)>24000000:raise ValueError('input exceeds 24 MB')
  out=reconcile(parse(raw),a.as_of)
 except (OSError,ValueError,OverflowError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(out,sort_keys=True));return int(a.fail_overdue and out['summary']['overdue']>0)
if __name__=='__main__':raise SystemExit(main())
