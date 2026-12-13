# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mailpolicy import CREDIT, assess, inventory

ROOT=Path(__file__).resolve().parent

class MailPolicyTests(unittest.TestCase):
    def test_multichunk_rr(self):
        r=assess([["v=DMARC1; p=re","ject; sp=quarantine; np=none; adkim=s"]])
        self.assertEqual(r["policy"]["queried_domain_declared"],"reject")
        self.assertEqual(r["policy"]["nonexistent_subdomain_if_org_policy"],"none")
        self.assertEqual(r["policy"]["dkim_alignment"],"s")

    def test_nonmatching_txt_not_duplicate(self):
        r=assess(["other-intention=1","v=DMARC1; p=reject"])
        self.assertEqual(r["dmarc_candidate_records"],1)
        self.assertFalse(r["issues"])

    def test_multiple_dmarc_records_discarded(self):
        r=assess(["v=DMARC1; p=reject","v=DMARC1; p=none"])
        self.assertIsNone(r["policy"])
        self.assertEqual(r["issues"],["multiple_dmarc_records_discarded"])

    def test_version_position_and_case(self):
        for s in ("p=reject; v=DMARC1","v=dmarc1; p=reject"):
            self.assertEqual(assess([s])["issues"],["version_missing_misplaced_or_invalid"])

    def test_historic_sampling_and_test_mode(self):
        r=assess(["v=DMARC1; p=reject; sp=quarantine; pct=5; t=y"])
        self.assertEqual(r["policy"]["queried_domain_test_mode_preference"],"quarantine")
        self.assertEqual(r["policy"]["existing_subdomain_test_mode_preference"],"none")
        self.assertIn("historic_tag:pct",r["issues"])

    def test_reporting_fallback(self):
        r=assess(["v=DMARC1; rua=mailto:mail@example.test"])
        self.assertEqual(r["policy"]["condition"],"rfc9989_aggregate_reporting_fallback")
        self.assertEqual(r["policy"]["queried_domain_declared"],"none")

    def test_missing_p_invalid_rua(self):
        r=assess(["v=DMARC1; rua=mailto:missing-domain"])
        self.assertEqual(r["policy"]["condition"],"no_processing_in_invalid_policy_branch")

    def test_invalid_subdomain_rule(self):
        r=assess(["v=DMARC1; p=reject; sp=invalid; rua=mailto:a@example.test"])
        self.assertIn("invalid_value:sp",r["issues"])
        self.assertEqual(r["policy"]["condition"],"rfc9989_aggregate_reporting_fallback")

    def test_duplicate_tag_prefers_no_guess(self):
        r=assess(["v=DMARC1; p=reject; p=none"])
        self.assertIsNone(r["policy"])
        self.assertIn("duplicate_tag:p",r["issues"])

    def test_reporting_address_minimization(self):
        inp="v=DMARC1; p=reject; rua=mailto:private@example.test!4m,https://collector.example.test/a"
        r=assess([inp])
        self.assertNotIn("example.test",json.dumps(r))
        self.assertEqual(r["reporting"]["rua"],dict(valid_uri_shapes=2,invalid_uri_shapes=0,historic_size_suffixes=1))

    def test_ten_thousand_row_batch(self):
        items=inventory({"policies":[{"id":f"sample{i}","txt_records":["v=DMARC1; p=reject"]} for i in range(10000)]})
        self.assertEqual(len(items),10000)
        self.assertTrue(all(not x["issues"] for x in items))

    def test_inventory_cli_and_gate(self):
        source=ROOT/"inventory-example.json"
        p=subprocess.run([sys.executable,str(ROOT/"mailpolicy.py"),"--inventory",str(source),"--require-clear"],
                         capture_output=True,text=True)
        self.assertEqual(p.returncode,3)
        self.assertIn(CREDIT,p.stderr)
        obj=json.loads(p.stdout)
        self.assertEqual(obj["counts"],{"policies":4,"review":3})
        self.assertEqual(obj["input_sha256"],hashlib.sha256(source.read_bytes()).hexdigest())

    def test_txt_cli_and_non_ascii(self):
        cmd=[sys.executable,str(ROOT/"mailpolicy.py"),"--txt"]
        p=subprocess.run([*cmd,str(ROOT/"single-example.txt")],capture_output=True,text=True)
        self.assertEqual(p.returncode,0)
        self.assertEqual(json.loads(p.stdout)["policies"][0]["policy"]["queried_domain_declared"],"reject")
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"bad";f.write_text("v=DMARC1; p=réject",encoding="utf-8")
            r=subprocess.run([*cmd,str(f)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertEqual(r.stdout,"")
