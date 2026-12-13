from evidence_binder import bind,parse,read
import tempfile,pathlib,hashlib,io,zipfile,json
def fail(f):
 try:f()
 except (ValueError,OSError):return True
 return False
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);a=p/'alpha.txt';b=p/'beta.txt';a.write_bytes(b'redacted test evidence');b.write_bytes(b'second safe fixture')
 x=dict(name=a.name,control='CTRL-A',sha256=hashlib.sha256(a.read_bytes()).hexdigest())
 y=dict(name=b.name,control='CTRL-B',sha256=hashlib.sha256(b.read_bytes()).hexdigest())
 m=dict(bundle='sample',evidence=[x,y])
 v=bind(m,[str(a),str(b)])
 with zipfile.ZipFile(io.BytesIO(v)) as f:
  assert f.read('evidence/alpha.txt')==a.read_bytes()
  assert [r['control'] for r in json.loads(f.read('index.json'))['evidence']]==['CTRL-A','CTRL-B']
 assert v==bind(dict(m,evidence=[y,x]),[str(b),str(a)])
 assert fail(lambda:bind(m,[str(a)]))
 assert fail(lambda:bind(m,[str(a),str(a)]))
 assert fail(lambda:bind(dict(m,evidence=[dict(x,sha256='0'*64),y]),[str(a),str(b)]))
 assert fail(lambda:bind(dict(m,evidence=[dict(x,name='../alpha.txt'),y]),[str(a),str(b)]))
 assert fail(lambda:bind(dict(m,evidence=[x,dict(x,name='ALPHA.txt')]),[str(a),str(b)]))
 assert fail(lambda:parse('{"bundle":"a","bundle":"b","evidence":[]}'))
 assert fail(lambda:read(a,1))
