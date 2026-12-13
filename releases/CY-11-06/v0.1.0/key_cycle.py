# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_.:@/-]{1,120}',x):raise ValueError('invalid opaque identifier')
 return x
def day(v):
 if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',v):raise ValueError('expected YYYY-MM-DD')
 return dt.date.fromisoformat(v)
def exact(d,fields):
 if not isinstance(d,dict) or set(d)!=set(fields.split()):raise ValueError('expected fields '+fields)
def review(d,asof):
 now=day(asof);exact(d,'policies inventory')
 if any(not isinstance(x,list) or len(x)>50000 for x in d.values()):raise ValueError('invalid collection limit')
 rules={};seen=set();out=[];counts={x:0 for x in ('retired','unmapped','missing_rotation','overdue','due_soon','current')}
 for x in d['policies']:
  exact(x,'id max_days warning_days');k=label(x['id']);m=x['max_days'];w=x['warning_days']
  if k in rules or type(m) is not int or type(w) is not int or not 1<=m<=3650 or not 0<=w<=m:raise ValueError('invalid or duplicate policy')
  rules[k]=(m,w)
 for x in d['inventory']:
  exact(x,'vault key owner policy state rotated')
  v,k,owner,p=map(label,(x['vault'],x['key'],x['owner'],x['policy']))
  rotated=None if x['rotated'] is None else day(x['rotated']);state=x['state']
  if (v,k) in seen or state not in ('active','retired') or (rotated is not None and rotated>now):raise ValueError('invalid or duplicate inventory row')
  seen.add((v,k));due=None;remain=None
  if state=='retired':status='retired'
  elif p not in rules:status='unmapped'
  elif rotated is None:status='missing_rotation'
  else:
   m,w=rules[p];due=rotated+dt.timedelta(days=m);remain=(due-now).days
   status='overdue' if remain<0 else ('due_soon' if remain<=w else 'current')
  counts[status]+=1
  out.append(dict(vault=v,key=k,owner=owner,status=status,rotation_due=due.isoformat() if due else None,days_remaining=remain))
 states=('overdue','missing_rotation','unmapped','due_soon','current','retired')
 out.sort(key=lambda x:(states.index(x['status']),x['rotation_due'] or '9999-12-31',x['vault'],x['key']))
 return dict(as_of=asof,counts=counts,inventory=out)
def parse(raw):
 def pairs(rows):
  o={}
  for k,v in rows:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Build a rotation queue from offline vault/HSM metadata');p.add_argument('source');p.add_argument('--as-of',required=True);p.add_argument('--fail-on-gaps',action='store_true')
 a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':raw=sys.stdin.buffer.read(16000001)
  else:
   with open(a.source,'rb') as f:raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('input exceeds 16 MB')
  o=review(parse(raw),a.as_of)
 except (ValueError,OSError,OverflowError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_gaps and any(o['counts'][k] for k in ('unmapped','missing_rotation','overdue')))
if __name__=='__main__':raise SystemExit(main())
