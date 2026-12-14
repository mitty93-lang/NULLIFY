import argparse,json,re,sys
from datetime import datetime
from collections import defaultdict,Counter
def inspect(d):
 if not isinstance(d,dict) or set(d)!={'permits','sessions'} or any(not isinstance(v,list) or len(v)>50000 for v in d.values()):raise ValueError('invalid export')
 def token(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,64}',x))
 def times(x):
  values=[]
  for k in ('start','end'):
   t=x[k]
   if not isinstance(t,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',t):raise ValueError('expected UTC seconds')
   values.append(datetime.fromisoformat(t[:-1]+'+00:00'))
  if values[0]>=values[1]:raise ValueError('nonpositive work window')
  return values
 permit={};groups=defaultdict(list);seen=set();out=[]
 for r in d['permits']:
  if not isinstance(r,dict) or set(r)!={'id','vendor','cell','start','end','approval'} or any(not token(r[k]) for k in ('id','vendor','cell')) or r['id'] in permit or r['approval'] not in ('approved','withdrawn','pending'):raise ValueError('invalid permit')
  permit[r['id']]=(r,times(r))
 for r in d['sessions']:
  if not isinstance(r,dict) or set(r)!={'id','permit','vendor','cell','start','end','recorded'} or any(not token(r[k]) for k in ('id','permit','vendor','cell')) or r['id'] in seen or type(r['recorded']) is not bool:raise ValueError('invalid session')
  seen.add(r['id']);a,b=times(r);notes=[];p=permit.get(r['permit'])
  if p is None:notes.append('permit_not_observed')
  else:
   ref,(c,e)=p
   if ref['approval']!='approved':notes.append('permit_not_approved')
   if (r['vendor'],r['cell'])!=(ref['vendor'],ref['cell']):notes.append('permit_scope_differs')
   if a<c or b>e:notes.append('outside_window')
  if not r['recorded']:notes.append('recording_not_observed')
  item={'session':r['id'],'permit':r['permit'],'elapsed_seconds':int((b-a).total_seconds()),'review':notes};out.append(item)
  groups[(r['vendor'],r['cell'])].append((a,b,item))
 for s in groups.values():
  end=None;owner=None
  for start,finish,item in sorted(s,key=lambda z:(z[0],z[1],z[2]['session'])):
   if end is not None and start<end:
    for x in (item,owner):
     if 'overlap_same_vendor_cell' not in x['review']:x['review'].append('overlap_same_vendor_cell')
   if end is None or finish>end:end=finish;owner=item
 return {'sessions':sorted(out,key=lambda x:x['session']),'issue_counts':dict(sorted(Counter(i for x in out for i in x['review']).items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='MaintenanceProof | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('export');a=p.parse_args()
 try:
  with open(a.export,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(inspect(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('MaintenanceProof:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
