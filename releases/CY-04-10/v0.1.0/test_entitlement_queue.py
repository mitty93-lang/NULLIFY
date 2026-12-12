# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from entitlement_queue import baseline,make_queue,observed

ROOT=Path(__file__).resolve().parent
EXPECTED=(ROOT/"example-baseline.json").read_text()
OBSERVED=(ROOT/"example-entitlements.csv").read_text()


class TestQueue(unittest.TestCase):
    def setUp(self):
        self.baseline=baseline(EXPECTED)
        self.observed=observed(OBSERVED)

    def queue(self):
        return list(make_queue(self.baseline,self.observed))

    def test_roles_overlap_without_duplication(self):
        self.assertEqual(len(self.baseline["analyst-001"]),3)

    def test_missing_permission(self):
        self.assertIn(("analyst-001","billing/reports","read","review_missing_access"),self.queue())

    def test_unexpected_permission(self):
        self.assertIn(("analyst-001","billing/reports","export","review_unexpected_access"),self.queue())

    def test_unmapped_subject_separate_from_unexpected_access(self):
        self.assertIn(("unmapped-002","billing/reports","read","investigate_unmapped_principal"),self.queue())
        self.assertIn(("account-retired","billing/reports","read","review_unexpected_access"),self.queue())

    def test_idempotent_export_duplicate(self):
        self.assertEqual(self.observed,observed(OBSERVED+"analyst-001,billing/reports,approve\n"))

    def test_unchanged_permissions_produce_no_tasks(self):
        self.assertFalse(list(make_queue(self.baseline,self.baseline)))

    def test_order_independent(self):
        lines=OBSERVED.splitlines()
        other=observed("\n".join([lines[0],*reversed(lines[1:])]))
        self.assertEqual(self.queue(),list(make_queue(self.baseline,other)))

    def test_unknown_role(self):
        d=json.loads(EXPECTED);d["principals"]["analyst-001"].append("unknown")
        with self.assertRaisesRegex(ValueError,"unknown"):
            baseline(json.dumps(d))

    def test_rejects_spreadsheet_formula_prefix(self):
        with self.assertRaisesRegex(ValueError,"identifier"):
            observed("principal,resource,permission\n=ENTRY,resource,read\n")

    def test_rejects_ambiguous_headers_and_fields(self):
        for raw in ("principal,resource,permission,permission\n",
                    "principal,resource,permission\nalpha,one,read,write\n"):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                observed(raw)

    def test_expansion_cap(self):
        with patch("entitlement_queue.MAX_BINDINGS",3), self.assertRaisesRegex(ValueError,"bindings"):
            baseline(EXPECTED)

    def test_cli_sends_credit_and_writes_csv_before_no_other_messages(self):
        cmd=[sys.executable,str(ROOT/"entitlement_queue.py"),str(ROOT/"example-baseline.json")]
        a=subprocess.run(cmd+[str(ROOT/"example-entitlements.csv")],capture_output=True,text=True,check=True)
        self.assertIn("Adam Joseph Rivers",a.stderr)
        self.assertEqual(a.stdout.splitlines()[0],"principal,resource,permission,review")
        self.assertEqual(len(a.stdout.splitlines()),5)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"bad.csv");p.write_text("wrong\n")
            b=subprocess.run(cmd+[str(p)],capture_output=True,text=True)
            self.assertEqual((b.returncode,b.stdout),(2,""))
