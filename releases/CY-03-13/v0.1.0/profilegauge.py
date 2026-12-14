import argparse,json,re,sys
import xml.etree.ElementTree as ET
NS='http://www.microsoft.com/networking/WLAN/profile/v1'
V2='https://www.microsoft.com/networking/WLAN/profile/v2'
def canon(b):
 if len(b)>1024*1024:raise ValueError('profile exceeds 1 MiB')
 text=b.decode('utf-8-sig')
 if '\0' in text or '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():raise ValueError('DTD, entities or NUL not allowed')
 root=ET.fromstring(text)
 if root.tag!='{'+NS+'}WLANProfile':raise ValueError('expected Windows WLAN profile XML v1 namespace')
 def q(z):return '{'+NS+'}'+z
 if any(e.tag.rsplit('}',1)[-1] in ('keyMaterial','Password','password','sharedKey') for e in root.iter()):raise ValueError('remove shared-key and credential elements before review')
 def one(node,tag,required=True):
  elements=node.findall(tag)
  if len(elements)>1 or (required and not elements):raise ValueError('duplicate or missing profile field')
  return elements[0] if elements else None
 def scalar(e):
  if e is None:return None
  s=(e.text or '').strip()
  if len(e) or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',s):raise ValueError('malformed scalar profile field')
  return s
 def boolean(e):
  s=scalar(e)
  if s not in (None,'true','false','1','0'):raise ValueError('invalid XML boolean')
  return None if s is None else s in ('1','true')
 msm=one(root,q('MSM'));sec=one(msm,q('security'));auth=one(sec,q('authEncryption'))
 return {'authentication':scalar(one(auth,q('authentication'))),'encryption':scalar(one(auth,q('encryption'))),'useOneX':boolean(one(auth,q('useOneX'),False)),'connectionMode':scalar(one(root,q('connectionMode'),False)),'transitionMode':boolean(one(auth,'{'+V2+'}transitionMode',False))}
def compare(b,p):
 if not isinstance(p,dict) or set(p)!={'authentication','encryption','useOneX','connectionMode','transitionMode'}:raise ValueError('invalid policy shape')
 out=canon(b); notes=[]
 for k in ('authentication','encryption','connectionMode'):
  desired=p[k]
  if not isinstance(desired,list) or not desired or len(desired)>32 or any(not isinstance(x,str) or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',x) for x in desired) or len(set(desired))!=len(desired):raise ValueError('invalid approved profile values')
  if out[k] is None:notes.append(k+'_not_recorded')
  elif out[k] not in desired:notes.append(k+'_outside_policy')
 for k in ('useOneX','transitionMode'):
  if type(p[k]) is not bool:raise ValueError('boolean requirement needed')
  if out[k] is None:notes.append(k+'_not_recorded')
  elif out[k]!=p[k]:notes.append(k+'_does_not_match')
 return {'observed':out,'status':'review' if notes else 'matches_declared_policy','issues':notes}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def read(f,n):
 with open(f,'rb') as h:b=h.read(n+1)
 if len(b)>n:raise ValueError('input too large')
 return b
def main():
 p=argparse.ArgumentParser(description='ProfileGauge | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('policy');p.add_argument('profile');a=p.parse_args()
 try:
  result=compare(read(a.profile,1024*1024),json.loads(read(a.policy,65536).decode('utf-8'),object_pairs_hook=unique))
  print(json.dumps(result,indent=2));return 0 if not result['issues'] else 1
 except (OSError,ValueError,RecursionError,ET.ParseError) as e:print('ProfileGauge:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
