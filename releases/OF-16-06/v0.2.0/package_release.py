"""Rebuild this exact source-only release from the manifest."""
import hashlib,re,sys,zipfile
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
sums=(root/'SHA256SUMS').read_bytes(); files={'SHA256SUMS':sums}
for line in sums.decode('ascii').splitlines():
 digest,name=line.split('  ',1);p=PurePosixPath(name)
 if p.is_absolute() or '..' in p.parts or '\\' in name or name in files or not re.fullmatch(r'[0-9A-Za-z._/-]+',name):raise ValueError('invalid manifest path')
 f=root/name
 if f.is_symlink() or not f.is_file():raise ValueError('missing source')
 b=f.read_bytes()
 if hashlib.sha256(b).hexdigest()!=digest:raise ValueError('source hash mismatch')
 files[name]=b
with zipfile.ZipFile(sys.argv[1],'x') as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
