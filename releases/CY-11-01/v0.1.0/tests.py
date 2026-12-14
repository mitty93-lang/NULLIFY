from column_signal import inspect,shape
x=b'PRIVATE_HEADER,other\r\nexample@example.test,192.0.2.1\r\npublic text,2001:db8::1\r\n'
def f(fn):
 try:fn()
 except (ValueError,UnicodeError):return True
 return False
cases=[
 lambda:inspect(x,True)['matched_cells']==3,
 lambda:inspect(x,True)['rows']==2,
 lambda:inspect(x,False)['rows']==3,
 lambda:inspect(x,True)['columns'][1]['shapes']==dict(ip_address=2),
 lambda:'PRIVATE_HEADER' not in str(inspect(x,True)),
 lambda:'example@example.test' not in str(inspect(x,True)),
 lambda:shape('550e8400-e29b-41d4-a716-446655440000')=='uuid_like',
 lambda:shape('+12025550100')=='international_phone_like',
 lambda:shape('256.0.0.1') is None,
 lambda:inspect(b'col,other\n"one,two",plain\n',True)['rows']==1,
 lambda:f(lambda:inspect(b'h,x\nvalue\n',True)),
 lambda:f(lambda:inspect(b'A\x00B',True)),
 lambda:f(lambda:inspect(b'h\n\xff\n',True)),
 lambda:inspect(b'header\n'+b'example@example.test\n'*10000,True)['matched_cells']==10000,
]
for i,t in enumerate(cases,1):assert t(),i
