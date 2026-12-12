# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from evidence_bundle import make,verify,put

ROOT=Path(__file__).resolve().parent
PLAN=ROOT/"example-plan.json"


class Bundle(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name)
        self.zip=self.d/"one.zip"

    def create(self):
        return make(ROOT,PLAN,self.zip)

    def copied_plan(self,change):
        x=json.loads(PLAN.read_bytes());change(x)
        p=self.d/"plan.json";p.write_text(json.dumps(x));return p

    def rewrite(self,fn):
        self.create()
        with ZipFile(self.zip) as z: members={n:z.read(n) for n in z.namelist()}
        p=self.d/"changed.zip"
        with ZipFile(p,"w") as z:
            for name,raw in fn(members).items():put(z,name,raw)
        return p

    def test_create_and_verify(self):
        self.assertEqual(self.create(),verify(self.zip))
        self.assertEqual(verify(self.zip)["verified_items"],2)

    def test_deterministic_output(self):
        a=self.create();b=make(ROOT,PLAN,self.d/"again.zip")
        self.assertEqual(a,b);self.assertEqual(self.zip.read_bytes(),(self.d/"again.zip").read_bytes())

    def test_originals_unchanged(self):
        old=(ROOT/"example-log.txt").read_bytes()
        self.create();self.assertEqual((ROOT/"example-log.txt").read_bytes(),old)

    def test_no_clobber(self):
        self.zip.write_bytes(b"preserve")
        with self.assertRaises(FileExistsError): self.create()
        self.assertEqual(self.zip.read_bytes(),b"preserve")

    def test_archive_digest_pin(self):
        result=self.create()
        self.assertEqual(verify(self.zip,result["archive_sha256"]),result)
        with self.assertRaisesRegex(ValueError,"archive digest"): verify(self.zip,"0"*64)

    def test_changed_member_detected(self):
        def change(d):
            k="evidence/log-01.bin";d[k]=b"Z"+d[k][1:];return d
        with self.assertRaisesRegex(ValueError,"member digest"):verify(self.rewrite(change))

    def test_unknown_member_detected(self):
        with self.assertRaisesRegex(ValueError,"unexpected bundle"):verify(self.rewrite(lambda d:{**d,"extra":b"added"}))

    def test_parent_path_rejected(self):
        p=self.copied_plan(lambda d:d["items"][0].update(path="../example-log.txt"))
        with self.assertRaisesRegex(ValueError,"relative"):make(ROOT,p,self.zip)
        self.assertFalse(self.zip.exists())

    def test_symlink_rejected(self):
        p=self.copied_plan(lambda d:d["items"].__setitem__(slice(None),[{"id":"link","path":"linked.txt"}]))
        try:(self.d/"linked.txt").symlink_to(ROOT/"example-log.txt")
        except OSError:self.skipTest("symlinks not available on this environment")
        with self.assertRaisesRegex(ValueError,"link"):make(self.d,p,self.zip)

    def test_manifest_excludes_source_paths(self):
        self.create()
        with ZipFile(self.zip) as z:self.assertNotIn(b"example-log.txt",z.read("MANIFEST.json"))

    def test_invalid_recorded_timestamp(self):
        p=self.copied_plan(lambda d:d.update(prepared_at="2026-02-30T00:00:00Z"))
        with self.assertRaises(ValueError):make(ROOT,p,self.zip)

    def test_cli_build_and_verify(self):
        cmd=[sys.executable,str(ROOT/"evidence_bundle.py")]
        a=subprocess.run(cmd+["build",str(ROOT),str(PLAN),str(self.zip)],capture_output=True,check=True)
        b=subprocess.run(cmd+["verify",str(self.zip)],capture_output=True,check=True)
        self.assertEqual(json.loads(a.stdout),json.loads(b.stdout))
        self.assertIn(b"Adam Joseph Rivers",a.stderr)
