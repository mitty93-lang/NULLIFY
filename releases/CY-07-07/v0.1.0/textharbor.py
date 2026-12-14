import argparse,json,re,sys,unicodedata
from html.parser import HTMLParser
from collections import Counter
SKIP={'script','style','template','noscript','iframe','object','embed','svg','math','canvas','video','audio','textarea','select','button','input','img','link','base','meta'}
VOID={'input','img','link','base','meta','embed'}
BLOCK={'p','div','article','main','section','aside','header','footer','h1','h2','h3','h4','h5','h6','li','br','tr','ul','ol','blockquote','pre','hr'}
class Snapshot(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.hidden=[];self.lines=[];self.removed=Counter();self.suppressed_chars=0
 def handle_starttag(self,name,attrs):
  if self.hidden:
   if name in SKIP and name not in VOID:self.hidden.append(name)
   return
  if name in SKIP:
   self.removed[name]+=1
   if name not in VOID:self.hidden.append(name)
   return
  if name in BLOCK:self.lines.append('\n')
 def handle_startendtag(self,name,attrs):
  if self.hidden:return
  if name in SKIP:
   self.removed[name]+=1
   if name not in VOID:self.hidden.append(name)
  elif name in BLOCK:self.lines.append('\n')
 def handle_endtag(self,name):
  if self.hidden:
   if name==self.hidden[-1]:self.hidden.pop()
   return
  if name in BLOCK:self.lines.append('\n')
 def handle_data(self,data):
  if self.hidden:self.suppressed_chars+=len(data)
  else:self.lines.append(data)
 def handle_comment(self,_):self.removed['comment']+=1
def convert(b,limit):
 if type(limit) is not int or not 1<=limit<=200000 or len(b)>2*1024*1024:raise ValueError('input or output limit exceeded')
 src=b.decode('utf-8-sig')
 if '\0' in src:raise ValueError('NUL byte in HTML')
 p=Snapshot();p.feed(src);p.close()
 normalized=''.join(('\n' if c=='\r' else c) for c in ''.join(p.lines) if c in '\t\n\r' or unicodedata.category(c) not in ('Cc','Cf','Cs'))
 text='\n'.join(k for x in normalized.splitlines() if (k:=re.sub(r'\s+',' ',x).strip()))
 return {'plain_text':text[:limit],'truncated':len(text)>limit,'removed_containers':dict(sorted(p.removed.items())),'ended_inside_suppressed_container':bool(p.hidden)}
def main():
 p=argparse.ArgumentParser(description='TextHarbor | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');p.add_argument('--limit',type=int,default=12000);a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(2*1024*1024+1)
  print(json.dumps(convert(b,a.limit),indent=2,ensure_ascii=True));return 0
 except (ValueError,OSError,RecursionError) as e:print('TextHarbor:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
