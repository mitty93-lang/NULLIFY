from secret_hush import scan
import io,json
dummy=b'simulated-fixture-value'
example=b'# local demonstration\nEXAMPLE_API_KEY='+dummy+b'\n-----BEGIN PRIVATE KEY-----\n'
def run(data=example):return scan(io.BytesIO(data))
def f(data):
 try:run(data)
 except ValueError:return True
 return False
cases=[
 lambda:run()['findings']==[dict(line=2,kind='credential_like_assignment'),dict(line=3,kind='private_key_header')],
 lambda:dummy.decode() not in json.dumps(run()),
 lambda:run(b'api_key=\n')['total_findings']==0,
 lambda:run(b'api_key=replace_me\n')['total_findings']==0,
 lambda:run(b'api_key="${ENV_TOKEN}"\n')['total_findings']==0,
 lambda:run(b'auth_token=process.env.MY_TOKEN\n')['total_findings']==0,
 lambda:run(b'export app_password='+dummy)['total_findings']==1,
 lambda:run(b'"api-key": "'+dummy+b'",\n')['total_findings']==1,
 lambda:run(b'# api_key='+dummy)['total_findings']==0,
 lambda:run(b'api_key=x # explanatory comment')['total_findings']==0,
 lambda:run(b'-----BEGIN PUBLIC KEY-----\n')['total_findings']==0,
 lambda:f(b'a\0b'),
 lambda:f(b'a'*65537),
 lambda:run((b'api_key='+dummy+b'\n')*20000)['total_findings']==20000,
]
for i,check in enumerate(cases,1):assert check(),i
