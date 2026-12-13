# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile
from make_example import FILE,PRE,demo
from wheelweave import CREDIT,inspect
ROOT=Path(__file__).resolve().parent

class WheelTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name)/"demo.whl"

    def result(self,alter=None):
        demo(self.p,alter)
        return inspect(self.p)

    def test_exact_bytes(self):
        r=self.result()
        self.assertEqual(r["record_status"],"matches")
        self.assertEqual(r["archive_sha256"],hashlib.sha256(self.p.read_bytes()).hexdigest())

    def test_dependency_inventory(self):
        r=self.result()["package"]
        self.assertEqual(r["name"],"wheelweave-demo")
        self.assertEqual(r["tags"],["py3-none-any"])
        self.assertEqual(r["requires_distribution_names"],["example-dependency"])
        self.assertNotIn("python_version",json.dumps(r))

    def test_same_size_change(self):
        r=self.result(lambda f:f.update({FILE:b"x"+f[FILE][1:]}))
        self.assertEqual(r["differences"],[{"file":FILE,"result":"hash_mismatch"}])

    def test_missing_and_unlisted(self):
        def patch(f):f.pop(FILE); f["surprise.txt"]=b"sample"
        r=self.result(patch)
        self.assertEqual({x["result"] for x in r["differences"]},{"missing","unlisted"})

    def test_size_mismatch(self):
        r=self.result(lambda f:f.update({FILE:b"x"}))
        self.assertEqual(r["differences"],[{"file":FILE,"result":"size_mismatch"}])

    def test_no_path_traversal(self):
        with self.assertRaisesRegex(ValueError,"member path"):
            self.result(lambda f:f.update({"../outside":b"no"}))

    def test_weak_digest(self):
        record=PRE+"/RECORD"
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            self.result(lambda f:f.update({record:f[record].replace(b"sha256=",b"sha1=")}))

    def test_duplicate_record(self):
        key=PRE+"/RECORD"
        with self.assertRaisesRegex(ValueError,"duplicate RECORD"):
            self.result(lambda f:f.update({key:f[key]+f[key].splitlines()[0]+b"\n"}))

    def test_metadata_identity_mismatch(self):
        key=PRE+"/METADATA"
        with self.assertRaisesRegex(ValueError,"metadata differs"):
            self.result(lambda f:f.update({key:f[key].replace(b"Version: 1.0",b"Version: 2.0")}))

    def test_legacy_signature_report(self):
        key=PRE+"/RECORD.jws"
        r=self.result(lambda f:f.update({key:b"not verified"}))
        self.assertEqual(r["legacy_signature_members"],[key])
        self.assertEqual(r["record_status"],"matches")

    def test_cli_code_and_credit(self):
        demo(self.p,lambda f:f.update({FILE:b"changed"}))
        r=subprocess.run([sys.executable,str(ROOT/"wheelweave.py"),str(self.p)],capture_output=True,text=True)
        self.assertEqual(r.returncode,3)
        self.assertIn(CREDIT,r.stderr)
        self.assertEqual(json.loads(r.stdout)["record_status"],"review")

    def test_duplicate_archive_member(self):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with ZipFile(self.p,"w") as z:z.writestr("some",b"one");z.writestr("some",b"two")
        with self.assertRaisesRegex(ValueError,"duplicate"):inspect(self.p)
