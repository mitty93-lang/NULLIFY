# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import codecs
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

from desk_latch import DISABLE, read_profile

ROOT=Path(__file__).resolve().parent

class Check(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.src=self.root/"origin.rdp"
        self.original=(ROOT/"example-profile.rdp").read_bytes()
        self.src.write_bytes(self.original)
        self.dst=self.root/"restricted.rdp"

    def cli(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"desk_latch.py"),*map(str,args)],capture_output=True,text=True,timeout=10)

    def test_audit_identifies_missing_and_enabled_controls(self):
        r=self.cli("audit",self.src)
        self.assertEqual(r.returncode,1,r.stderr)
        data=json.loads(r.stdout)
        self.assertEqual(data["controls"]["redirectclipboard"],"replace")
        self.assertEqual(data["controls"]["redirectprinters"],"add")
        self.assertEqual(data["input_sha256"],hashlib.sha256(self.original).hexdigest())
        self.assertIn("Adam Joseph Rivers",r.stderr)

    def test_generation_and_offline_readback(self):
        r=self.cli("harden",self.src,self.dst)
        self.assertEqual(r.returncode,0,r.stderr)
        b,d=read_profile(self.dst)
        self.assertTrue(b.startswith(codecs.BOM_UTF16_LE))
        self.assertIn("\r\n",b.decode("utf-16"))
        self.assertTrue(all(d[k][1:]==v for k,v in DISABLE.items()))
        self.assertEqual(d["full address"][2],"vdi.example.invalid:3389")
        self.assertEqual(d["desktopwidth"],("desktopwidth","i","1920"))
        self.assertEqual(json.loads(r.stdout)["output_sha256"],hashlib.sha256(b).hexdigest())
        self.assertEqual(self.src.read_bytes(),self.original)
        self.assertEqual(self.cli("audit",self.dst).returncode,0)

    def test_idempotent_copy(self):
        self.assertEqual(self.cli("harden",self.src,self.dst).returncode,0)
        dst2=self.root/"another.rdp"
        self.assertEqual(self.cli("harden",self.dst,dst2).returncode,0)
        self.assertEqual(self.dst.read_bytes(),dst2.read_bytes())

    def test_preserves_unicode_and_colons(self):
        self.src.write_bytes(codecs.BOM_UTF16_LE+("full address:s:vdi.example.invalid\r\n"
              "RemoteApplicationName:s:Résumé: Office\r\n").encode("utf-16-le"))
        self.assertEqual(self.cli("harden",self.src,self.dst).returncode,0)
        self.assertEqual(read_profile(self.dst)[1]["remoteapplicationname"],("RemoteApplicationName","s","Résumé: Office"))

    def test_utf16be(self):
        self.src.write_bytes(codecs.BOM_UTF16_BE+self.original.decode().encode("utf-16-be"))
        self.assertEqual(self.cli("harden",self.src,self.dst).returncode,0)

    def rejects(self,value):
        self.src.write_bytes(value)
        r=self.cli("harden",self.src,self.dst)
        self.assertEqual(r.returncode,2,r.stdout)
        self.assertFalse(self.dst.exists())
        return r

    def test_rejects_duplicate_case_variant(self):
        self.rejects(self.original+b"RedirectClipboard:i:0\n")

    def test_rejects_wrong_type_for_redirect(self):
        self.rejects(self.original.replace(b"redirectclipboard:i:1",b"redirectclipboard:s:off"))

    def test_rejects_missing_address(self):
        self.rejects(b"desktopwidth:i:1920\n")

    def test_refuses_credential_field_without_echo(self):
        r=self.rejects(self.original+b"password 51:b:1234abcd\n")
        self.assertNotIn("1234abcd",r.stderr+r.stdout)

    def test_refuses_signed_profile(self):
        r=self.rejects(self.original+b"signscope:s:Full Address\nsignature:s:TestFixture\n")
        self.assertIn("signed profile",r.stderr)

    def test_invalid_encoding_and_control(self):
        self.rejects(self.original+b"x:s:\xff\n")
        self.rejects(self.original+b"x:s:\x00\n")

    def test_never_overwrites(self):
        self.dst.write_text("keep")
        for out in (self.src,self.dst):
            self.assertEqual(self.cli("harden",self.src,out).returncode,2)
        self.assertEqual(self.dst.read_text(),"keep")
        self.assertEqual(self.src.read_bytes(),self.original)

    def test_receipt_does_not_contain_addresses_or_values(self):
        r=self.cli("harden",self.src,self.dst)
        self.assertEqual(r.returncode,0)
        self.assertNotIn("vdi.example.invalid",r.stderr+r.stdout)
        self.assertNotIn("3389",r.stderr+r.stdout)

    def test_large_valid_profile_and_size_bound(self):
        self.src.write_bytes(self.original+b"".join(f"setting{n}:s:fixture\n".encode() for n in range(10_000)))
        r=self.cli("harden",self.src,self.dst)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(len(read_profile(self.dst)[1]),10_017)
        self.dst.unlink()
        self.rejects(self.original + b" " * (1024*1024))

if __name__=="__main__":
    unittest.main()
