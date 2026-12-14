import argparse,hashlib,json,re,sys
from email import policy
from email.parser import BytesParser
EXEC={'.exe','.dll','.com','.scr','.bat','.cmd','.ps1','.msi','.vbs','.js','.jar','.sh','.app','.lnk'}
def identify(b):
 if b.startswith((b'MZ',b'\x7fELF')):return 'executable_header'
 if b.startswith((b'PK\x03\x04',b'PK\x05\x06',b'\x1f\x8b',b'7z\xbc\xaf\x27\x1c',b'Rar!')):return 'archive_header'
 if b.startswith(b'%PDF-'):return 'pdf_header'
 return 'unclassified'
def inventory(raw):
 if len(raw)>8*1024*1024:raise ValueError('message exceeds 8 MiB')
 root=BytesParser(policy=policy.default).parsebytes(raw)
 def all_parts(node,depth=0):
  if depth>24:raise ValueError('MIME nesting too deep')
  yield node
  if node.is_multipart() and node.get_content_type()!='message/rfc822':
   for child in node.iter_parts():yield from all_parts(child,depth+1)
 out=[];names=set();total=0
 for n,part in enumerate(all_parts(root),1):
  if n>3000:raise ValueError('too many MIME parts')
  if part.defects:raise ValueError('malformed MIME structure')
  disp=part.get_content_disposition();name=part.get_filename()
  if part.is_multipart():
   if part.get_content_type()=='message/rfc822':
    out.append({'part':n,'classification':'embedded_message','review':['embedded_message'],'size':None,'sha256':None})
   elif disp=='attachment':out.append({'part':n,'classification':'embedded_container','review':['multipart_attachment'],'size':None,'sha256':None})
   continue
  if disp!='attachment' and name is None:continue
  method=(part.get('Content-Transfer-Encoding') or '7bit').lower()
  if method not in ('base64','quoted-printable','7bit','8bit','binary'):raise ValueError('unsupported attachment transfer encoding')
  b=part.get_payload(decode=True)
  if not isinstance(b,bytes) or part.defects:raise ValueError('malformed attachment encoding')
  total+=len(b)
  if total>8*1024*1024:raise ValueError('decoded attachment bytes exceed limit')
  t=identify(b);signals=[]
  if not name:signals.append('missing_filename')
  else:
   if len(name)>256:raise ValueError('attachment name exceeds limit')
   lower=name.casefold()
   if lower in names:signals.append('duplicate_filename')
   names.add(lower)
   if '/' in name or '\\' in name or any(ord(c)<32 for c in name):signals.append('path_like_filename')
   if any(lower.rstrip(' .').endswith(x) for x in EXEC):signals.append('executable_filename')
  if t in ('executable_header','archive_header'):signals.append(t)
  if part.get_content_type()=='application/pdf' and t!='pdf_header':signals.append('pdf_type_header_mismatch')
  out.append({'part':n,'classification':t,'review':signals,'size':len(b),'sha256':hashlib.sha256(b).hexdigest()})
 return {'attachments':out,'decoded_bytes':total,'review_count':sum(bool(x['review']) for x in out)}
def main():
 p=argparse.ArgumentParser(description='AttachmentShelf | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8*1024*1024+1)
  # Bounded input and constrained recursion before parse.
  sys.setrecursionlimit(min(sys.getrecursionlimit(),500))
  print(json.dumps(inventory(b),indent=2));return 0
 except (OSError,ValueError,RecursionError,TypeError) as e:print('AttachmentShelf:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
