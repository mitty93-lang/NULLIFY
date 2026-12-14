import argparse,hashlib,json,re,sys,unicodedata
def atom(x):
 return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',x))
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def project(d):
 if not isinstance(d,dict) or set(d)!={'policy','records'}:raise ValueError('expected policy and records')
 p=d['policy'];r=d['records']
 if not isinstance(p,dict) or set(p)!={'id','source_boundary','target_boundary','fields'} or any(not atom(p[k]) for k in ('id','source_boundary','target_boundary')) or p['source_boundary']==p['target_boundary'] or not isinstance(p['fields'],list) or not 1<=len(p['fields'])<=100 or not isinstance(r,list) or len(r)>50000:raise ValueError('invalid boundary policy')
 fields=[];sources=set();outputs=set()
 for f in p['fields']:
  if not isinstance(f,dict) or set(f)!={'path','output','type','required','choices'} or not isinstance(f['path'],list) or not 1<=len(f['path'])<=8 or any(not atom(k) for k in f['path']) or not atom(f['output']) or f['output'] in outputs or tuple(f['path']) in sources or f['type'] not in ('id','enum','count','boolean') or type(f['required']) is not bool:raise ValueError('invalid or duplicate allowlist field')
  typ=f['type'];choices=f['choices']
  if not isinstance(choices,list) or len(choices)>100 or any(not atom(x) for x in choices) or len(set(choices))!=len(choices) or bool(choices)!=(typ=='enum'):raise ValueError('choices required only for enum')
  outputs.add(f['output']);sources.add(tuple(f['path']));fields.append(f)
 exported=[];omitted=0;seen=set()
 for x in r:
  if not isinstance(x,dict) or set(x)!={'id','values'} or not atom(x['id']) or x['id'] in seen or not isinstance(x['values'],dict):raise ValueError('invalid or duplicate record')
  seen.add(x['id']);out={}
  for f in fields:
   cur=x['values'];missing=False
   for step in f['path']:
    if not isinstance(cur,dict) or step not in cur:missing=True;break
    cur=cur[step]
   if missing:
    if f['required']:raise ValueError('required field is missing: '+f['output'])
    omitted+=1;continue
   typ=f['type'];valid=(atom(cur) if typ=='id' else (type(cur) is bool if typ=='boolean' else (type(cur) is int and 0<=cur<=10**9 if typ=='count' else atom(cur) and cur in f['choices'])))
   if not valid:raise ValueError('invalid value type for output field: '+f['output'])
   out[f['output']]=cur
  exported.append(out)
 records={'policy_id':p['id'],'target_boundary':p['target_boundary'],'records':exported}
 canonical_policy=dict(p,fields=[dict(f,choices=sorted(f['choices'])) for f in sorted(fields,key=lambda x:x['output'])])
 return {'transfer_preview':records,'receipt':{'policy_sha256':digest(canonical_policy),'preview_sha256':digest(records),'records':len(exported),'missing_optional_fields':omitted}}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def bad(token):raise ValueError('non-finite numbers are not JSON')
def main():
 p=argparse.ArgumentParser(description='BoundaryExport | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(project(json.loads(b.decode(),object_pairs_hook=unique,parse_constant=bad)),indent=2,sort_keys=True));return 0
 except (ValueError,OSError,RecursionError) as e:print('BoundaryExport:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
