# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import scam_receipt as sr

ROOT=Path(__file__).parent
EX=ROOT/"example-observations.json"

class Tests(unittest.TestCase):
    def setUp(self):self.d,self.digest=sr.read(EX)

    def test_counts_and_outcome(self):
        x=sr.report(self.d)
        self.assertEqual(x["counts_by_channel"],{"email":1,"sms":1})
        self.assertEqual(x["observations"][0]["declared_outcome"],"received_only")

    def test_minimal_default(self):
        x=sr.report(self.d)["observations"][0]
        self.assertNotIn("defanged_hosts",x)
        self.assertEqual(x["distinct_link_hosts"],1)

    def test_defang_and_omit_path(self):
        r=sr.report(self.d,True)
        self.assertEqual(r["observations"][0]["defanged_hosts"],["notice[.]example"])
        s=json.dumps(r)
        for x in ("https://","DISCARD-ME","second","marker"):
            self.assertNotIn(x,s)

    def test_unicode_dns_is_rendered_unambiguously(self):
        self.assertEqual(sr.domain("https://é.example/"),"xn--9ca[.]example")

    def test_link_user_info_schemes_ips_rejected(self):
        for url in ("https://someone@notice.example/a","file:///notice.example","http://127.0.0.1/","https://[::1]/"):
            with self.assertRaises(ValueError):sr.domain(url)

    def test_no_bare_or_ambiguous_host(self):
        for url in ("notice.example","http://notice.example:222/","http://localhost/","http://x%3A.example/"):
            with self.assertRaises(ValueError):sr.domain(url)

    def test_no_message_body_accepted(self):
        self.d["records"][0]["body"]="PRIVATE-MESSAGE"
        with self.assertRaisesRegex(ValueError,"invalid record"):sr.report(self.d)

    def test_duplicate_id_rejected(self):
        self.d["records"].append(copy.deepcopy(self.d["records"][0]))
        with self.assertRaisesRegex(ValueError,"invalid record"):sr.report(self.d)

    def test_bad_digest_rejected(self):
        self.d["records"][0]["evidence_sha256"]="unverified"
        with self.assertRaises(ValueError):sr.report(self.d)

    def test_deterministic_order(self):
        r=sr.report(self.d,True);self.d["records"].reverse()
        self.assertEqual(r,sr.report(self.d,True))

    def test_cli_and_no_input_echo(self):
        cmd=[sys.executable,str(ROOT/"scam_receipt.py")]
        x=subprocess.run(cmd+[str(EX),"--include-domains"],capture_output=True,check=True)
        self.assertEqual(json.loads(x.stdout)["input_sha256"],self.digest)
        self.assertIn(b"Adam Joseph Rivers",x.stderr)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"oops.json"; p.write_text('{"schema":"PRIVATE-MESSAGE"}')
            r=subprocess.run(cmd+[str(p)],capture_output=True)
            self.assertEqual((r.returncode,r.stdout),(2,b""))
            self.assertNotIn(b"PRIVATE-MESSAGE",r.stderr)
