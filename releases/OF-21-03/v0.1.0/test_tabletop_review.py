# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import unittest

from tabletop_review import CREDIT, review

NOW=date(2026,12,12)
ROOT=Path(__file__).resolve().parent


def item(key="d",**fields):
    return {"id":key,"outcome":"made","owner":"Team","evidence_ref":"Notes",**fields}


def run(records, ids=("d",)):
    return review({"required_decisions":[{"id":i} for i in ids],"recorded_decisions":records},NOW)


class ReviewTests(unittest.TestCase):
    def test_clean(self):
        r=run([item()])
        self.assertEqual(r["required_recorded_count"],1)
        self.assertEqual(r["decisions_with_findings"],0)

    def test_missing_and_unplanned_decisions(self):
        r=run([item("other")])
        self.assertEqual(r["decisions"][0]["findings"],["required_decision_not_recorded"])
        self.assertEqual(r["decisions"][1]["findings"],["decision_not_in_plan"])
        self.assertEqual(r["required_recorded_count"],0)

    def test_deferred_requires_follow_up(self):
        self.assertEqual(run([item(outcome="deferred",owner=None,evidence_ref=None)])["decisions"][0]["findings"],
                         ["decision_owner_missing","decision_evidence_missing","deferred_without_follow_up"])

    def test_overdue_and_missing_owner(self):
        r=run([item(follow_up={"status":"open","due_on":"2026-12-11"})])
        self.assertEqual(r["decisions"][0]["findings"],["follow_up_owner_missing","follow_up_overdue"])

    def test_due_today_or_closed(self):
        for follow in [{"status":"open","due_on":"2026-12-12","owner":"Team"},{"status":"closed","due_on":"2026-12-11"}]:
            with self.subTest(follow=follow):
                self.assertEqual(run([item(follow_up=follow)])["decisions_with_findings"],0)

    def test_rejects_invalid_or_duplicate(self):
        for records in ([item(outcome="other")],[item(),item()],[item(follow_up={"status":"open","due_on":"yesterday"})]):
            with self.subTest(records=records),self.assertRaises(ValueError):
                run(records)

    def test_cli_attribution_and_findings(self):
        p=subprocess.run([sys.executable,str(ROOT/"tabletop_review.py"),str(ROOT/"example.json"),"--as-of","2026-12-12"],capture_output=True,text=True)
        self.assertEqual(p.returncode,1)
        self.assertEqual(p.stderr.strip(),CREDIT)
        self.assertEqual(json.loads(p.stdout)["decisions_with_findings"],1)

    def test_invalid_cli_date(self):
        p=subprocess.run([sys.executable,str(ROOT/"tabletop_review.py"),str(ROOT/"example.json"),"--as-of","2026-02-30"],capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,"")
