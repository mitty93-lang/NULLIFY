# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from exception_gate import audit, read_register

ROOT = Path(__file__).resolve().parent
AS_OF = date(2026, 12, 12)


class TestGate(unittest.TestCase):
    def setUp(self):
        self.records = read_register(ROOT / "example-register.json")

    def check(self):
        return audit(self.records, AS_OF, 3)

    def test_expired_and_overdue(self):
        self.assertEqual(self.check()["results"][1]["blockers"],
                         ["approval_expired", "remediation_overdue"])

    def test_dates_inclusive(self):
        self.records[0]["approval"]["expires_on"] = "2026-12-12"
        self.assertEqual(self.check()["results"][0]["blockers"], [])

    def test_warning_threshold_inclusive(self):
        self.assertEqual(self.check()["results"][0]["warnings"], ["approval_expiring"])

    def test_closed_late_warns(self):
        self.assertEqual(self.check()["results"][2]["warnings"],
                         ["remediation_completed_late"])

    def test_closure_without_evidence(self):
        del self.records[2]["remediation"]["evidence"]
        self.assertIn("missing_closure_evidence", self.check()["results"][2]["blockers"])

    def test_approval_by_owner(self):
        self.records[0]["approval"]["approver"] = self.records[0]["owner"].upper()
        self.assertIn("self_approved_exception", self.check()["results"][0]["blockers"])

    def test_closure_by_owner(self):
        self.records[2]["remediation"]["verified_by"] = self.records[2]["owner"]
        self.assertIn("self_verified_closure", self.check()["results"][2]["blockers"])

    def test_pending_and_missing_evidence(self):
        self.records[0]["state"] = "pending"
        del self.records[0]["approval"]
        self.assertEqual(self.check()["results"][0]["blockers"],
                         ["approval_pending", "missing_approval_evidence"])

    def test_future_completion(self):
        self.records[2]["remediation"]["completed_on"] = "2026-12-13"
        self.assertIn("future_remediation_completion", self.check()["results"][2]["blockers"])

    def test_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "dupe.json")
            p.write_text('[{"id":"E","id":"F"}]')
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                read_register(p)

    def test_malformed_approval_window(self):
        self.records[0]["approval"]["expires_on"] = "2025-12-01"
        with self.assertRaisesRegex(ValueError, "precedes"):
            self.check()

    def test_cli_exit_codes_and_attribution(self):
        with tempfile.TemporaryDirectory() as d:
            sample = Path(d, "register.json")
            cmd = [sys.executable, str(ROOT / "exception_gate.py"), str(sample),
                   "--as-of", AS_OF.isoformat()]
            for records, status in [(self.records, 1), (self.records[:1], 0), ([], 2)]:
                sample.write_text(json.dumps(records))
                run = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(run.returncode, status, run.stderr)
                self.assertIn("Adam Joseph Rivers", run.stderr)
                if status == 2:
                    self.assertEqual(run.stdout, "")
                else:
                    self.assertEqual(json.loads(run.stdout)["blocked_records"], status)
