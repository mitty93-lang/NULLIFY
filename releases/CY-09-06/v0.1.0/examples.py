import io,zipfile
from pathlib import Path
for name, day in [("build-a.zip",12),("build-b.zip",13)]:
    with zipfile.ZipFile(name,"x") as z:
        z.writestr(zipfile.ZipInfo("app",(2026,12,day,0,0,0)), b"code")
