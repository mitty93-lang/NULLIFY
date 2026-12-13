# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,datetime as dt,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
def timestamp(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC YYYY-MM-DDTHH:MM:SSZ')
 return dt.datetime.fromisoformat(s)
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r'[a-zA-Z0-9_./:@+-]{1,200}',s):raise ValueError('invalid report or recipient identifier')
 return s
def cluster(doc):
 if not isinstance(doc,dict) or set(doc)!={'reports','window_minutes'}:raise ValueError('expected reports and window_minutes')
 w=doc['window_minutes']
 if type(w) is not int or not 1<=w<=1440:raise ValueError('window_minutes must be 1–1440')
 r=doc['reports']
 if not isinstance(r,list) or len(r)>100000:raise ValueError('expected at most 100000 reports')
 groups={};seen=set()
 for x in r:
  if not isinstance(x,dict) or set(x)!={'id','recipient','fingerprint','when','state'}:raise ValueError('invalid report fields')
  i=token(x['id']);p=token(x['recipient']);t=timestamp(x['when']);f=x['fingerprint'];s=x['state']
  if not isinstance(f,str) or not re.fullmatch('[a-fA-F0-9]{64}',f):raise ValueError('fingerprint must be SHA-256 hex')
  if s not in ('pending','reviewed','removed'):raise ValueError('invalid state')
  if i in seen:raise ValueError('duplicate report ID')
  seen.add(i);groups.setdefault(f.lower(),[]).append((t,i,p,s))
 out=[]
 for f,items in groups.items():
  items.sort()
  first=None;rows=[]
  for t,i,p,s in items:
   if first is None or t-first>dt.timedelta(minutes=w):
    rows=dict(fingerprint=f,start=t.isoformat().replace('+00:00','Z'),end=None,reports=[],recipient_summary={});out.append(rows);first=t
   rows['end']=t.isoformat().replace('+00:00','Z')
   rows['reports'].append(i)
   rows['recipient_summary'][p]=(t,i,s)
 for row in out:
  sums=row.pop('recipient_summary')
  row['recipients']=len(sums)
  row['pending_recipients']=sorted(p for p,x in sums.items() if x[2]=='pending')
  row['latest_report_by_recipient']=[dict(recipient=p,report_id=x[1],state=x[2]) for p,x in sorted(sums.items())]
 out.sort(key=lambda x:(-len(x['pending_recipients']),x['start'],x['fingerprint']))
 return dict(total_reports=len(r),clusters=out)
def parse(b):
 def pairs(x):
  o={}
  for k,v in x:
   if k in o:raise ValueError('duplicate JSON key')
   o[k]=v
  return o
 return json.loads(b,object_pairs_hook=pairs)
def main():
 p=argparse.ArgumentParser(description='Cluster exported phishing reports and identify pending mailbox review')
 p.add_argument('source');p.add_argument('--fail-pending',action='store_true');a=p.parse_args();print(C,file=sys.stderr)
 try:
  if a.source=='-':b=sys.stdin.buffer.read(24000001)
  else:
   with open(a.source,'rb') as f:b=f.read(24000001)
  if len(b)>24000000:raise ValueError('input exceeds 24 MB')
  x=cluster(parse(b))
 except (OSError,ValueError,RecursionError) as e:
  print('input error: '+str(e),file=sys.stderr);return 2
 print(json.dumps(x,sort_keys=True))
 return int(a.fail_pending and any(r['pending_recipients'] for r in x['clusters']))
if __name__=='__main__':raise SystemExit(main())
