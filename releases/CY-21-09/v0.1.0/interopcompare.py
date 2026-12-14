import argparse,csv,decimal,io,json,re,sys,unicodedata
from datetime import datetime,timezone
def read(p,limit=8*1024*1024):
 with open(p,'rb') as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError('input exceeds limit')
 return b.decode('utf-8-sig')
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def norm(value,rule):
 if value is None or value=='':
  if rule['nullable']:return None
  raise ValueError('required field empty')
 if not isinstance(value,str) or len(value)>2048:raise ValueError('expected bounded string atom')
 typ=rule['type']
 if typ=='text':return unicodedata.normalize('NFC',value.strip())
 if typ=='integer':
  if not re.fullmatch(r'[+-]?[0-9]{1,40}',value):raise ValueError('invalid integer')
  return int(value)
 if typ=='decimal':
  if not re.fullmatch(r'[+-]?(?:[0-9]{1,40})(?:\.[0-9]{1,40})?',value):raise ValueError('invalid decimal')
  return decimal.Decimal(value)
 if typ=='boolean':
  x=value.lower()
  if x not in ('true','false','1','0'):raise ValueError('invalid boolean')
  return x in ('true','1')
 if typ=='instant':
  if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)',value):raise ValueError('invalid timestamp')
  return datetime.fromisoformat(value.replace('Z','+00:00')).astimezone(timezone.utc)
 raise ValueError('unsupported field type')
def compare(spec,left,right):
 if not isinstance(spec,dict) or set(spec)!={'key','fields'} or not isinstance(spec['key'],str) or not isinstance(spec['fields'],list) or not 1<=len(spec['fields'])<=100:raise ValueError('invalid contract')
 names={};used={'csv':set(),'json':set()}
 for f in spec['fields']:
  if not isinstance(f,dict) or set(f)!={'name','type','nullable','csv','json'} or any(not isinstance(f[k],str) or not re.fullmatch('[A-Za-z0-9._-]{1,80}',f[k]) for k in ('name','csv','json')) or f['name'] in names or f['type'] not in ('text','integer','decimal','boolean','instant') or type(f['nullable']) is not bool:raise ValueError('invalid or duplicate field')
  names[f['name']]=f
  for k in used:
   if f[k] in used[k]:raise ValueError('duplicate mapped column')
   used[k].add(f[k])
 key=spec['key']
 if key not in names or names[key]['nullable'] or names[key]['type']!='text':raise ValueError('key must be required text')
 def index(rows,side):
  out={}
  for n,r in enumerate(rows,1):
   if n>50000 or not isinstance(r,dict) or not used[side]<=r.keys():raise ValueError(side+' record missing mapped fields or too many rows')
   values={k:norm(r[f[side]],f) for k,f in names.items()};i=values[key]
   if not isinstance(i,str) or not re.fullmatch('[A-Za-z0-9._-]{1,100}',i) or i in out:raise ValueError('duplicate or invalid opaque record ID')
   out[i]=values
  return out
 reader=csv.DictReader(io.StringIO(left,newline=''),strict=True)
 if reader.fieldnames is None or len(reader.fieldnames)!=len(set(reader.fieldnames)) or not used['csv']<=set(reader.fieldnames):raise ValueError('ambiguous or incomplete CSV header')
 def parsed_csv():
  for row in reader:
   if None in row or any(v is None for v in row.values()):raise ValueError('ragged CSV record')
   yield row
 if not isinstance(right,list):raise ValueError('JSON input must be a record array')
 a=index(parsed_csv(),'csv');b=index(right,'json');missing=sorted(a.keys()-b.keys());extra=sorted(b.keys()-a.keys());changed=[]
 for k in sorted(a.keys()&b.keys()):
  diff=sorted(f for f in names if a[k][f]!=b[k][f])
  if diff:changed.append({'key':k,'different_fields':diff})
 return {'conforms':not (missing or extra or changed),'only_csv':missing,'only_json':extra,'different':changed,'matched_records':len(a.keys()&b.keys())-len(changed)}
def main():
 p=argparse.ArgumentParser(description='InteropCompare | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('contract');p.add_argument('csv');p.add_argument('json');a=p.parse_args()
 try:
  o=compare(json.loads(read(a.contract),object_pairs_hook=unique),read(a.csv),json.loads(read(a.json),object_pairs_hook=unique))
  print(json.dumps(o,indent=2));return 0 if o['conforms'] else 1
 except (OSError,ValueError,OverflowError,RecursionError,csv.Error,decimal.DecimalException) as e:print('InteropCompare:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
