# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from sri_lock import CREDIT,build,entries,load,render,verify

R=Path(__file__).resolve().parent

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);self.root=Path(d.name)
        for p in ("demo.js","demo.css"):
            shutil.copy(R/p,self.root/p)
        self.m=load(R/"manifest.json")

    def test_exact_integrity_and_order(self):
        result=build(self.m,self.root)
        self.assertEqual([x["url"] for x in result["assets"]],["/demo.css","/demo.js"])
        for row in result["assets"]:
            data=(self.root/row["path"]).read_bytes()
            self.assertEqual(row["integrity"],"sha384-"+base64.b64encode(hashlib.sha384(data).digest()).decode())
            self.assertEqual(len(data),row["bytes"])

    def test_sha512(self):
        self.m["algorithm"]="sha512"
        result=build(self.m,self.root);self.assertEqual(verify(result,self.root)["matched"],2)
        self.assertTrue(all(a["integrity"].startswith("sha512-") for a in result["assets"]))

    def test_changed_and_removed_assets(self):
        lock=build(self.m,self.root)
        (self.root/"demo.js").write_text("void 0;")
        (self.root/"demo.css").unlink()
        self.assertEqual([a["status"] for a in verify(lock,self.root)["assets"]],["missing","changed"])

    def test_cross_origin_and_modules(self):
        self.m["assets"][1].update(url="https://example.org/asset.js",kind="module")
        result=render(build(self.m,self.root))
        self.assertIn('crossorigin="anonymous" type="module"',result)
        self.assertEqual(result.count('crossorigin='),1)

    def test_bad_urls(self):
        for v in ("//example.org/a.js","https://admin@example.org/x.js","https://example.org:443/x.js",
                  "/../asset.js","/x.js?a=1","/a.js#","/x%0a.js","javascript:alert(1)"):
            bad=copy.deepcopy(self.m);bad["assets"][1]["url"]=v
            with self.subTest(v=v),self.assertRaises(ValueError):build(bad,self.root)

    def test_no_escape_or_symlink(self):
        self.m["assets"][0]["path"]="../demo.css"
        with self.assertRaises(ValueError):build(self.m,self.root)
        self.m["assets"][0]["path"]="link.css"
        try:(self.root/"link.css").symlink_to(R/"demo.css")
        except OSError:self.skipTest("symlink creation not available")
        with self.assertRaises(ValueError):build(self.m,self.root)

    def test_duplicate_url(self):
        self.m["assets"][0]["url"]="/demo.js"
        with self.assertRaises(ValueError):build(self.m,self.root)

    def test_invalid_lock(self):
        lock=build(self.m,self.root)
        for bad in ("sha384-@","sha384-YQ==","sha512-YQ=="):
            clone=copy.deepcopy(lock);clone["assets"][0]["integrity"]=bad
            with self.subTest(bad=bad),self.assertRaises(ValueError):render(clone)

    def test_missing_rejected_during_build(self):
        (self.root/"demo.js").unlink()
        with self.assertRaises(FileNotFoundError):build(self.m,self.root)

    def test_cli_end_to_end(self):
        c=[sys.executable,str(R/"sri_lock.py")]
        args=["--root",str(self.root)]
        proc=subprocess.run(c+["build",str(R/"manifest.json"),*args],check=True,capture_output=True)
        self.assertIn(CREDIT.encode(),proc.stderr)
        self.assertEqual(proc.stdout,(R/"example-lock.json").read_bytes())
        lock=self.root/"lock.json";lock.write_bytes(proc.stdout)
        p=subprocess.run(c+["render",str(lock)],check=True,capture_output=True)
        self.assertEqual(p.stdout,(R/"example-tags.html").read_bytes())
        (self.root/"demo.js").write_bytes(b"")
        p=subprocess.run(c+["verify",str(lock),*args],capture_output=True)
        self.assertEqual(p.returncode,3)
        self.assertEqual(json.loads(p.stdout)["matched"],1)

    def test_duplicate_json_key(self):
        p=self.root/"m.json";p.write_text('{"assets":[],"assets":[]}')
        with self.assertRaises(ValueError):load(p)

    def test_max_file_size(self):
        file=self.root/"demo.js"
        with file.open("r+b") as f:f.truncate(32*1024*1024+1)
        with self.assertRaisesRegex(ValueError,"byte cap"):build(self.m,self.root)
