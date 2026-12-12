# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Automated development assistance: ChatGPT
import unittest,tempfile,pathlib,subprocess,sys,json
import pcrbaseline as t
class Tests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def f(self,name,text): p=self.p/name;p.write_text(text);return p
    def fixture(self,hexchar="a",index=0): return "sha256:\n  "+str(index)+": 0x"+hexchar*64+"\n"
    def runcli(self,a,b): return subprocess.run([sys.executable,t.__file__,str(a),str(b)],capture_output=True,text=True)
    def test_parse(self): self.assertEqual(t.load(self.f("a",self.fixture("A"))),{("sha256",0):"a"*64})
    def test_banks(self): self.assertEqual(len(t.load(self.f("a",self.fixture()+"sha1:\n  3: 0x"+"a"*40+"\n"))),2)
    def test_wrong_length(self):
        with self.assertRaises(ValueError): t.load(self.f("a","sha256:\n  0: 0x12\n"))
    def test_duplicate_bank(self):
        with self.assertRaises(ValueError): t.load(self.f("a",self.fixture()+self.fixture()))
    def test_duplicate_index(self):
        with self.assertRaises(ValueError): t.load(self.f("a",self.fixture()+"  0: 0x"+"a"*64+"\n"))
    def test_empty_bank(self):
        with self.assertRaises(ValueError): t.load(self.f("a",self.fixture()+"sha1:\n"))
    def test_unknown_bank(self):
        with self.assertRaises(ValueError): t.load(self.f("a","other:\n  0: 0x12\n"))
    def test_index_range(self):
        with self.assertRaises(ValueError): t.load(self.f("a",self.fixture(index=32)))
    def test_missing_unexpected(self):
        self.assertEqual([x["status"] for x in t.compare({("sha256",0):"a"},{("sha256",1):"b"})],["missing","unexpected"])
    def test_cli_match(self):
        a=self.f("a",self.fixture());r=self.runcli(a,a);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)["status"],"match");self.assertIn("Adam Joseph Rivers",r.stderr)
    def test_cli_drift(self):
        r=self.runcli(self.f("a",self.fixture()),self.f("b",self.fixture("b")));self.assertEqual(r.returncode,1);self.assertEqual(json.loads(r.stdout)["pcrs"][0]["status"],"changed")
    def test_cli_invalid(self):
        r=self.runcli(self.f("a","not PCR data"),self.f("b",self.fixture()));self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,"")
