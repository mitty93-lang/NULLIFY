# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@-]{1,120}',s):raise ValueError('invalid label')
 return s
def ts(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(s)
def exact(v,f):
 if not isinstance(v,dict) or set(v)!=set(f.split()):raise ValueError('expected fields '+f)
def queue(x,asof):
 now=ts(asof);exact(x,'policy cases')
 if any(not isinstance(v,list) or len(v)>50000 for v in x.values()):raise ValueError('invalid list size')
 rules={};seen=set();summary={};rows=[]
 states=('new','assigned','closed')
 for a in x['policy']:
  exact(a,'category owner acknowledgement_minutes escalation_minutes');k=ident(a['category']);ident(a['owner']);ack=a['acknowledgement_minutes'];esc=a['escalation_minutes']
  if k in rules or type(ack) is not int or type(esc) is not int or not 1<=ack<=esc<=43200:raise ValueError('invalid or duplicate routing policy')
  rules[k]=a
 for a in x['cases']:
  exact(a,'id category received state assignee acknowledged');i=ident(a['id']);k=ident(a['category']);state=a['state'];t=ts(a['received'])
  actor=a['assignee'];ack=ts(a['acknowledged']) if a['acknowledged'] is not None else None
  if actor is not None:ident(actor)
  if i in seen or state not in states or t>now or (ack is not None and not t<=ack<=now):raise ValueError('invalid duplicate, state or time')
  if state in ('assigned','closed') and actor is None:raise ValueError('assigned and closed cases require an assignee')
  if state=='closed' and ack is None:raise ValueError('closed case needs acknowledgment evidence')
  seen.add(i);rule=rules.get(k);due=es=None
  if state=='closed':status='closed'
  elif not rule:status='unrouted'
  elif actor is None:status='needs_assignment'
  elif ack is not None:status='acknowledged'
  else:status='awaiting_ack'
  escalated=late=False
  if rule:
   due=t+dt.timedelta(minutes=rule['acknowledgement_minutes']);es=t+dt.timedelta(minutes=rule['escalation_minutes'])
   late=(ack or now)>due
   escalated=state!='closed' and ack is None and now>=es
  summary[status]=summary.get(status,0)+1
  rows.append(dict(id=i,category=k,state=status,assigned_to=actor,routing_owner=rule['owner'] if rule else None,ack_due=due.isoformat().replace('+00:00','Z') if due else None,acknowledgment_late=late,escalation_due=escalated,received=a['received']))
 rows.sort(key=lambda r:(r['state']=='closed',not r['escalation_due'],not r['acknowledgment_late'],r['received'],r['id']))
 return dict(as_of=asof,cases=rows,counts=summary,escalations=sum(r['escalation_due'] for r in rows))
def parse(raw):
 def pairs(xs):
  o={}
  for k,v in xs:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Build a redacted trust-and-safety handoff queue');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-escalation',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=queue(parse(raw),a.as_of)
 except (OSError,ValueError,OverflowError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_escalation and o['escalations']>0)
if __name__=='__main__':raise SystemExit(main())
