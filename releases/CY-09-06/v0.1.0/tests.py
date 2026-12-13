from build_diff import compare
import io,zipfile
def z(items,comment=b''):
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w') as f:
  f.comment=comment
  for item in items:
   name,value,*mod=item
   i=zipfile.ZipInfo(name,mod[0] if mod else (2026,12,12,0,0,0))
   f.writestr(i,value)
 return out.getvalue()
a=z([('docs/readme',b'doc'),('app',b'code')])
b=z([('docs/readme',b'doc'),('app',b'code',(2026,12,13,0,0,0))])
def cmp(x=a,y=b):return compare(io.BytesIO(x),io.BytesIO(y))
def err(x):
 try:cmp(x,a)
 except (ValueError,zipfile.BadZipFile):return True
 return False
cases=[
 lambda:cmp(a,a)['equal'],
 lambda:cmp()['metadata_changes']=={'app':['time']} and not cmp()['content_changes'],
 lambda:cmp(a,z([('docs/readme',b'DOC'),('app',b'code')]))['content_changes']==['docs/readme'],
 lambda:cmp(a,z([('new',b'1')]))['right_only']==['new'],
 lambda:cmp(a,z([('new',b'1')]))['left_only']==['app','docs/readme'],
 lambda:cmp(a,z([('app',b'code'),('docs/readme',b'doc')]))['order_changed'],
 lambda:cmp(a,z([('docs/readme',b'doc'),('app',b'code')],b'rebuild'))['archive_comment_changed'],
 lambda:err(z([('../missing',b'a')])),
 lambda:err(z([('C:/missing',b'a')])),
 lambda:err(b'not a zip'),
 lambda:cmp(z([('part/'+str(i),b'v') for i in range(4000)]),z([('part/'+str(i),b'v') for i in range(4000)]))['equal'],
]
for i,t in enumerate(cases,1):assert t(),i
