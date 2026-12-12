# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Automated development assistance: ChatGPT
import unittest, tempfile, pathlib, json, subprocess, sys
import fwinventory as t
class Tests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def fixture(self,name,rows):
        p=self.p/name;p.write_text(json.dumps({"Devices":rows}));return p
    def rows(self,**d): return [{"DeviceId":k,"Version":v} for k,v in d.items()]
    def runcli(self,a,b): return subprocess.run([sys.executable,t.__file__,str(a),str(b)],capture_output=True,text=True)
    def test_match(self): self.assertEqual(t.compare({"x":"1"},{"x":"1"})[0]["status"],"match")
    def test_changed(self): self.assertEqual(t.compare({"x":"1"},{"x":"2"})[0]["status"],"changed")
    def test_add_missing(self): self.assertEqual([r["status"] for r in t.compare({"a":"1"},{"b":"2"})],["missing","added"])
    def test_load(self): self.assertEqual(t.load(self.fixture("a",self.rows(a="1"))),{"a":"1"})
    def test_duplicate(self):
        with self.assertRaises(ValueError): t.load(self.fixture("a",self.rows(a="1")*2))
    def test_empty(self):
        with self.assertRaises(ValueError): t.load(self.fixture("a",[]))
    def test_missing_version(self):
        with self.assertRaises(ValueError): t.load(self.fixture("a",[{"DeviceId":"x"}]))
    def test_duplicate_json(self):
        p=self.p/"a";p.write_text('{"Devices":[],"Devices":[]}')
        with self.assertRaises(ValueError): t.load(p)
    def test_cli_match(self):
        a=self.fixture("a",self.rows(a="1"));r=self.runcli(a,a);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)["status"],"match");self.assertIn("Adam Joseph Rivers",r.stderr)
    def test_cli_drift(self):
        r=self.runcli(self.fixture("a",self.rows(a="1")),self.fixture("b",self.rows(a="2")));self.assertEqual(r.returncode,1);self.assertEqual(json.loads(r.stdout)["status"],"drift")
    def test_cli_invalid(self):
        r=self.runcli(self.p/"missing",self.p/"missing");self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,"")
