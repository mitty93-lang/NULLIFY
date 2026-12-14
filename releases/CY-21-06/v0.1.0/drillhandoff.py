import argparse,json,re,sys
from datetime import datetime
from collections import defaultdict
def tabletop(d):
 if not isinstance(d,dict) or set(d)!={'opened','injects','actions'}:raise ValueError('invalid exercise export')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,64}',s))
 def ts(s):
  if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('expected UTC seconds')
  return datetime.fromisoformat(s[:-1]+'+00:00')
 opened=ts(d['opened']);spec={};groups=defaultdict(list);seen=set()
 if any(not isinstance(d[k],list) or len(d[k])>30000 for k in ('injects','actions')):raise ValueError('invalid arrays')
 for i in d['injects']:
  if not isinstance(i,dict) or set(i)!={'id','role','deadline_seconds'} or not tok(i['id']) or not tok(i['role']) or type(i['deadline_seconds']) is not int or not 0<=i['deadline_seconds']<=604800 or i['id'] in spec:raise ValueError('invalid or duplicate exercise inject')
  spec[i['id']]=i
 for a in d['actions']:
  if not isinstance(a,dict) or set(a)!={'id','inject','role','time','kind'} or any(not tok(a[x]) for x in ('id','inject','role')) or a['id'] in seen or a['inject'] not in spec or a['kind'] not in ('accepted','completed'):raise ValueError('invalid action')
  seen.add(a['id']);t=ts(a['time'])
  if t<opened:raise ValueError('action predates exercise')
  groups[a['inject']].append((t,a['id'],a['kind'],a['role']))
 out={}
 for k,i in sorted(spec.items()):
  take=None;finish=None;prev=None;invalid=[]
  for when,key,kind,role in sorted(groups[k]):
   if prev==when:raise ValueError('ambiguous same-time actions')
   prev=when
   if role!=i['role']:invalid.append([key,'wrong_role'])
   elif kind=='accepted' and take is None:take=key
   elif kind=='completed' and take is not None and finish is None:finish=(key,int((when-opened).total_seconds()))
   else:invalid.append([key,'duplicate_or_out_of_sequence'])
  passed=finish is not None and finish[1]<=i['deadline_seconds']
  out[k]={'role':i['role'],'accepted':take,'completed':finish[0] if finish else None,'elapsed_seconds':finish[1] if finish else None,'outcome':'met' if passed else ('late' if finish else 'not_completed'),'unaccepted':invalid}
 return {'results':out,'completed_count':sum(x['completed'] is not None for x in out.values())}
def unique(pairs):
 o={}
 for k,v in pairs:
  if k in o:raise ValueError('duplicate JSON key')
  o[k]=v
 return o
def main():
 p=argparse.ArgumentParser(description='DrillHandoff | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('file');a=p.parse_args()
 try:
  with open(a.file,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(tabletop(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print('DrillHandoff:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
