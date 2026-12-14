# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse,collections,csv,io,ipaddress,json,re,sys
C='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — https://github.com/mitty93-lang/NULLIFY'
EMAIL=re.compile(r'[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})+\Z')
UUID=re.compile(r'[A-Fa-f0-9]{8}-(?:[A-Fa-f0-9]{4}-){3}[A-Fa-f0-9]{12}\Z')
PHONE=re.compile(r'\+[1-9][0-9]{7,14}\Z')
def shape(s):
 s=s.strip()
 if not s or len(s)>256:return None
 if EMAIL.fullmatch(s):return 'email_like'
 if UUID.fullmatch(s):return 'uuid_like'
 if PHONE.fullmatch(s):return 'international_phone_like'
 if ('.' in s or ':' in s) and '%' not in s:
  try:ipaddress.ip_address(s);return 'ip_address'
  except ValueError:pass
 return None
def inspect(binary,headers):
 if len(binary)>12*1024**2:raise ValueError('input exceeds 12 MiB')
 text=binary.decode('utf-8-sig')
 if '\0' in text:raise ValueError('binary input not supported')
 with io.StringIO(text,newline='') as stream:
  reader=csv.reader(stream,strict=True)
  first=next(reader,None)
  if not first or len(first)>500:raise ValueError('expected 1–500 CSV columns')
  acc=[collections.Counter() for _ in first];total=0
  def add(row):
   nonlocal total
   if len(row)!=len(acc):raise ValueError('inconsistent column count')
   total+=1
   if total>100000:raise ValueError('too many rows')
   for j,value in enumerate(row):
    found=shape(value)
    if found:acc[j][found]+=1
  if not headers:add(first)
  for row in reader:add(row)
 return dict(rows=total,columns=[dict(column=j+1,shapes=dict(sorted(v.items()))) for j,v in enumerate(acc)],matched_cells=sum(sum(v.values()) for v in acc))
def main():
 p=argparse.ArgumentParser(description='Count sensitive-value shapes in a local CSV without emitting data');p.add_argument('source');p.add_argument('--no-header',action='store_true');p.add_argument('--fail-on-matches',action='store_true');a=p.parse_args();print(C,file=sys.stderr)
 try:
  limit=12*1024**2+1
  if a.source=='-':raw=sys.stdin.buffer.read(limit)
  else:
   with open(a.source,'rb') as f:raw=f.read(limit)
  o=inspect(raw,not a.no_header)
 except (ValueError,OSError,csv.Error) as e:
  print('input error: invalid or oversized CSV',file=sys.stderr);return 2
 print(json.dumps(o,sort_keys=True));return int(a.fail_on_matches and o['matched_cells']>0)
if __name__=='__main__':raise SystemExit(main())
