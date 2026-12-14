import json,sys,calendar,re
from datetime import datetime,timedelta,timezone
def run(d):
 if not isinstance(d,dict) or set(d)!={'start','hours','feeds','received'}:raise ValueError('invalid shape')
 def stamp(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:00:00Z',s):raise ValueError('expected UTC hour')
  return datetime.strptime(s,'%Y-%m-%dT%H:00:00Z').replace(tzinfo=timezone.utc)
 start=stamp(d['start']);h=d['hours'];f=d['feeds'];r=d['received']
 if type(h)!=int or not 1<=h<=744 or not isinstance(f,list) or not 1<=len(f)<=200 or any(not isinstance(x,str) or not re.fullmatch('[A-Za-z0-9_-]{1,64}',x) for x in f) or len(f)!=len(set(f)) or not isinstance(r,list) or len(r)>200000:raise ValueError('invalid feeds, hours or receipts')
 seen={x:set() for x in f}
 for row in r:
  if not isinstance(row,list) or len(row)!=2 or not isinstance(row[0],str) or row[0] not in seen:raise ValueError('unknown feed')
  t=stamp(row[1]);i=(t-start)//timedelta(hours=1)
  if not 0<=i<h or i in seen[row[0]]:raise ValueError('duplicate or out-of-window receipt')
  seen[row[0]].add(i)
 return {k:{'observed':len(seen[k]),'missing':[ (start+timedelta(hours=i)).strftime('%Y-%m-%dT%H:00:00Z') for i in range(h) if i not in seen[k]]} for k in sorted(f)}
def main():
 import argparse
 p=argparse.ArgumentParser(description='FeedGrid | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC')
 p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('input too large')
  print(json.dumps(run(json.loads(b.decode())),indent=2));return 0
 except (ValueError,OSError,OverflowError,RecursionError) as e:print('FeedGrid:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
