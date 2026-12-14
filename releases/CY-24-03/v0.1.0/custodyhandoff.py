import argparse,json,re,sys
from datetime import datetime
from collections import Counter
def custody(d):
 if not isinstance(d,dict) or set(d)!={'opening','handoffs'} or any(not isinstance(x,list) or len(x)>50000 for x in d.values()):raise ValueError('invalid export')
 def tok(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,64}',x))
 def moment(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC seconds')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 rows={};seen=set();events=[]
 for r in d['opening']:
  if not isinstance(r,dict) or set(r)!={'asset','custodian','time'} or not tok(r['asset']) or not tok(r['custodian']) or r['asset'] in rows:raise ValueError('invalid opening custody row')
  rows[r['asset']]=[moment(r['time']),r['custodian']]
 for x in d['handoffs']:
  if not isinstance(x,dict) or set(x)!={'asset','receipt','from','to','witness_a','witness_b','time'} or any(not tok(x[k]) for k in ('asset','receipt','from','to','witness_a','witness_b')) or x['asset'] not in rows or x['receipt'] in seen or x['from']==x['to']:raise ValueError('invalid custody handoff')
  seen.add(x['receipt']);events.append((moment(x['time']),x['receipt'],x))
 out=[];last_event={}
 for t,receipt,r in sorted(events):
  k=r['asset']; current=rows[k]; reasons=[]
  if last_event.get(k)==t:raise ValueError('ambiguous same-time handoff')
  last_event[k]=t
  if t<=current[0]:reasons.append('handoff_does_not_follow_current_record')
  if r['from']!=current[1]:reasons.append('origin_not_current_custodian')
  if len({r['from'],r['to'],r['witness_a'],r['witness_b']})!=4:reasons.append('witnesses_not_independent')
  if not reasons:rows[k]=[t,r['to']]
  out.append({'receipt':receipt,'asset':k,'accepted':not reasons,'issues':reasons})
 return {'current':{k:{'time':v[0].isoformat(),'custodian':v[1]} for k,v in sorted(rows.items())},'handoffs':out,'issue_counts':dict(sorted(Counter(i for r in out for i in r['issues']).items()))}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='CustodyHandoff | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('export');a=p.parse_args()
 try:
  with open(a.export,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(custody(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('CustodyHandoff:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
