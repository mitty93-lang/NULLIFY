# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# NULLIFY project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import contextlib, hashlib, io, json, tempfile, unittest
from pathlib import Path
from fwcheck import main, load_manifest

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name); self.image=self.root/'image.bin'; self.image.write_bytes(b'synthetic firmware fixture')
        self.m=self.root/'manifest.json'; self.good=hashlib.sha256(self.image.read_bytes()).hexdigest()
        self.write({'schema':'nullify-fw-v1','images':{'test':self.good}})
    def write(self, obj): self.m.write_text(json.dumps(obj))
    def check(self, code, image_id='test'):
        out,err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            self.assertEqual(main([str(self.m),image_id,str(self.image)]),code)
        return json.loads((out if code!=2 else err).getvalue())
    def test_match(self): self.assertEqual(self.check(0)['status'],'MATCH')
    def test_modified(self): self.image.write_bytes(b'changed'); self.assertEqual(self.check(1)['status'],'MISMATCH')
    def test_unknown(self): self.check(2,'missing')
    def test_missing_image(self): self.image.unlink(); self.check(2)
    def test_missing_manifest(self): self.m.unlink(); self.check(2)
    def test_invalid_hash(self): self.write({'schema':'nullify-fw-v1','images':{'test':'abc'}}); self.check(2)
    def test_duplicate(self): self.m.write_text('{"schema":"nullify-fw-v1","images":{"test":"'+self.good+'","test":"'+self.good+'"}}'); self.check(2)
    def test_bad_schema(self): self.write({'schema':'wrong','images':{'test':self.good}}); self.check(2)
    def test_bad_identifier(self): self.write({'schema':'nullify-fw-v1','images':{'../test':self.good}}); self.check(2)
    def test_bad_json(self): self.m.write_text('{'); self.check(2)
    def test_empty_images(self): self.write({'schema':'nullify-fw-v1','images':{}}); self.check(2)
    def test_no_write(self): before=self.image.read_bytes(); self.check(0); self.assertEqual(self.image.read_bytes(),before)
