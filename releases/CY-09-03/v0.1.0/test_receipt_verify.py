# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from receipt_verify import CREDIT, parse_receipt

ROOT = Path(__file__).resolve().parent


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.artifact = self.dir / "sample.txt"
        self.receipt = self.dir / "sample-receipt.json"
        self.public = self.dir / "sample-public.pem"
        self.signature = self.dir / "sample.sig"
        for p in (self.artifact,self.receipt,self.public):
            shutil.copyfile(ROOT/p.name,p)
        self.signature.write_bytes(base64.b64decode((ROOT/"sample-signature.b64").read_bytes()))

    def run_cli(self):
        return subprocess.run([sys.executable,str(ROOT/"receipt_verify.py"),str(self.artifact),
                               str(self.receipt),str(self.signature),str(self.public)],capture_output=True,text=True)

    def check_state(self, status, code=1):
        p = self.run_cli()
        self.assertEqual(p.returncode,code,p.stderr)
        self.assertEqual(p.stderr.strip(),CREDIT)
        r=json.loads(p.stdout)
        self.assertEqual(r["status"],status)
        return r

    def test_valid_sample(self):
        r=self.check_state("verified",0)
        self.assertTrue(r["signature_verified"] and r["artifact_verified"])

    def test_altered_receipt(self):
        self.receipt.write_bytes(self.receipt.read_bytes()+b" ")
        r=self.check_state("signature_not_verified")
        self.assertFalse(r["signature_verified"])

    def test_altered_signature(self):
        data=self.signature.read_bytes()
        self.signature.write_bytes(bytes([data[0]^1])+data[1:])
        self.check_state("signature_not_verified")

    def test_different_key(self):
        private=self.dir/"transient-test-key.pem"
        try:
            subprocess.run(["openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048",
                            "-out",str(private)],check=True,capture_output=True)
            subprocess.run(["openssl","pkey","-in",str(private),"-pubout","-out",str(self.public)],
                           check=True,capture_output=True)
            self.check_state("signature_not_verified")
        finally:
            private.unlink(missing_ok=True)

    def test_same_size_tamper(self):
        data=self.artifact.read_bytes()
        self.artifact.write_bytes(b"X"+data[1:])
        r=self.check_state("digest_mismatch")
        self.assertTrue(r["signature_verified"])
        self.assertFalse(r["artifact_verified"])

    def test_wrong_size(self):
        self.artifact.write_bytes(self.artifact.read_bytes()+b"!")
        self.check_state("size_mismatch")

    def test_wrong_name(self):
        self.artifact=self.artifact.rename(self.dir/"different.txt")
        self.check_state("filename_mismatch")

    def test_missing_artifact(self):
        self.artifact.unlink()
        p=self.run_cli()
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,"")

    def test_invalid_key_format(self):
        self.public.write_bytes(b"not a public key")
        p=self.run_cli()
        self.assertEqual(p.returncode,2)
        self.assertIn("expected a PEM",p.stderr)

    def test_receipt_validation(self):
        row=json.loads(self.receipt.read_bytes())
        for updates in ({"size":True},{"name":"bad name"},{"sha256":"X"*64},{"schema":"unknown"}):
            with self.subTest(updates=updates),self.assertRaises(ValueError):
                parse_receipt(json.dumps(row|updates).encode())
        with self.assertRaisesRegex(ValueError,"duplicate receipt key"):
            parse_receipt(b'{"name":"a","name":"b"}')
