# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Write a benign metadata fixture wheel; it does not install the fixture."""
import argparse
import base64
import csv
import hashlib
import io
import sys
from zipfile import ZipFile, ZipInfo
from wheelweave import CREDIT

PRE="wheelweave_demo-1.0.dist-info"
FILE="wheelweave_demo/__init__.py"


def demo(path,alter=None):
    files={FILE:b"# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC\n",
           PRE+"/METADATA":b"Metadata-Version: 2.1\nName: wheelweave-demo\nVersion: 1.0\nRequires-Dist: example-dependency>=1; python_version >= '3.11'\n\n",
           PRE+"/WHEEL":b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n\n"}
    record=io.StringIO(newline="");w=csv.writer(record,lineterminator="\n")
    for k,b in sorted(files.items()):
        w.writerow((k,"sha256="+base64.urlsafe_b64encode(hashlib.sha256(b).digest()).decode().rstrip("="),len(b)))
    w.writerow((PRE+"/RECORD","",""));files[PRE+"/RECORD"]=record.getvalue().encode()
    if alter:alter(files)
    with ZipFile(path,"x") as z:
        for k,b in sorted(files.items()):
            info=ZipInfo(k,(2026,12,13,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
            z.writestr(info,b)


if __name__=="__main__":
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("output")
    demo(p.parse_args().output)
