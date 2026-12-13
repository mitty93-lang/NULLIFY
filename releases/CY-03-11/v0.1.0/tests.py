from pcap_receipt import summarize
import io,struct,base64
def cap(packets=(),endian='<',nano=False,snap=65535):
 mag=0xa1b23c4d if nano else 0xa1b2c3d4
 return struct.pack(endian+'IHHIIII',mag,2,4,0,0,snap,1)+b''.join(struct.pack(endian+'IIII',s,u,c,o)+b'Z'*c for s,u,c,o in packets)
sample=cap([(65,0,3,6),(63,1,2,2),(121,0,1,1)])
def run(data=sample,w=60):return summarize(io.BytesIO(data),w)
def f(fn):
 try:fn()
 except ValueError:return True
 return False
cases=[
 lambda:run()['packet_count']==3,
 lambda:run()['captured_bytes']==6 and run()['original_bytes']==9,
 lambda:run()['truncated_packets']==1,
 lambda:run()['reversed_timestamp_steps']==1,
 lambda:run()['earliest']==(63,1) and run()['latest']==(121,0),
 lambda:[x['packets'] for x in run()['buckets']]==[2,1],
 lambda:run(cap([(1,999999999,0,0)],'>',True))['timestamp_units_per_second']==1000000000,
 lambda:run(cap())['earliest'] is None,
 lambda:f(lambda:run(sample[:-1])),
 lambda:f(lambda:run(cap([(1,1000000,0,0)]))),
 lambda:f(lambda:run(cap([(1,0,3,2)]))),
 lambda:f(lambda:run(cap([(1,0,3,4)],snap=2))),
 lambda:f(lambda:run(b'not a capture or different dialect')),
 lambda:run(cap([(1,0,0,0)]*20000))['packet_count']==20000,
]
for i,check in enumerate(cases,1):assert check(),i
