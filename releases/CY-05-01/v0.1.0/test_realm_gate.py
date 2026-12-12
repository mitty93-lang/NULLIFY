import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from realm_gate import check,unique
ROOT=Path(__file__).resolve().parent
EX=ROOT/"example-realm.json"
REALM=json.loads(EX.read_text())

class Tests(unittest.TestCase):
    def test_closed_profile(self):
        self.assertTrue(check(REALM,"closed")["passed"])
        self.assertFalse(check(REALM,"open")["passed"])

    def test_open_profile(self):
        self.assertTrue(check({**REALM,"registrationAllowed":True},"open")["passed"])

    def test_boolean_not_coerced(self):
        report=check({**REALM,"verifyEmail":"true"},"closed")
        self.assertEqual(report["realms"][0]["settings"]["verifyEmail"],"invalid_type")

    def test_missing_is_not_defaulted(self):
        r=dict(REALM)
        r.pop("bruteForceProtected")
        self.assertEqual(check(r,"closed")["realms"][0]["settings"]["bruteForceProtected"],"missing")

    def test_tls_literal_and_policy(self):
        self.assertTrue(check({**REALM,"sslRequired":"ALL"},"closed")["passed"])
        self.assertEqual(check({**REALM,"sslRequired":"external"},"closed")["realms"][0]["settings"]["sslRequired"],"mismatch")
        self.assertEqual(check({**REALM,"sslRequired":"anything"},"closed")["realms"][0]["settings"]["sslRequired"],"invalid_value")

    def test_many_realms_and_redaction(self):
        a=check([REALM,{**REALM,"realm":"realm-hidden","clients":[{"secret":"test-secret"}],"verifyEmail":False}],"closed")
        self.assertEqual([r["realm_index"] for r in a["realms"]],[1,2])
        self.assertFalse(a["passed"])
        self.assertNotIn("test-secret",json.dumps(a))
        self.assertNotIn("realm-hidden",json.dumps(a))

    def test_duplicate_json_keys(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            json.loads('{"realm":"r","realm":"s"}',object_pairs_hook=unique)

    def test_cli_exit_states(self):
        cmd=[sys.executable,str(ROOT/"realm_gate.py"),str(EX)]
        a=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(a.returncode,0,a.stderr)
        self.assertIn("Adam Joseph Rivers",a.stderr)
        b=subprocess.run([*cmd,"--registration","open"],capture_output=True,text=True)
        self.assertEqual(b.returncode,1,b.stderr)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.json"; p.write_text('{"secret":"test-secret",}')
            c=subprocess.run([sys.executable,str(ROOT/"realm_gate.py"),str(p)],capture_output=True,text=True)
            self.assertEqual(c.returncode,2)
            self.assertNotIn("test-secret",c.stderr)
            self.assertFalse(c.stdout)
