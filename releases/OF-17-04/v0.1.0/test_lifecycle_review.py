# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lifecycle_review import CREDIT, review

AS_OF = date(2026,12,12)
ENTRY = Path(__file__).with_name("lifecycle_review.py")


def device(**override):
    return {"id":"device-01", "update_owner":"Clinical Engineering",
            "support_through":"2028-01-01","actions":[], **override}


def one(**kw):
    return review({"devices":[device(**kw)]}, AS_OF, 30)["devices"][0]


class LifecycleTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(one()["findings"], [])

    def test_missing_ownership_and_date(self):
        self.assertEqual(one(update_owner=None,support_through=None)["findings"],["update_owner_missing","support_date_missing"])

    def test_support_boundaries(self):
        for d, flags in [("2026-12-11",["support_ended"]),("2026-12-12",["support_ends_within_window"]),
                         ("2027-01-11",["support_ends_within_window"]),("2027-01-12",[])]:
            with self.subTest(date=d):
                self.assertEqual(one(support_through=d)["findings"],flags)

    def test_open_actions(self):
        r=one(actions=[{"id":"overdue","status":"open","due_on":"2026-12-11","owner":"Team"},
                       {"id":"missing","status":"open"},{"id":"closed","status":"closed"},
                       {"id":"today","status":"open","due_on":"2026-12-12","owner":"Team"}])
        self.assertEqual(r["flagged_actions"],[
            {"id":"missing","findings":["action_owner_missing","action_due_date_missing"]},
            {"id":"overdue","findings":["action_overdue"]},
            {"id":"today","findings":["action_due_within_window"]}])

    def test_rejects_malformed_fields(self):
        for kw in [{"support_through":"20260201"},{"support_through":"2026-02-30"},
                   {"update_owner":42},{"actions":None},{"actions":[{"id":"a","status":"pending"}]}]:
            with self.subTest(fields=kw), self.assertRaises(ValueError):
                one(**kw)

    def test_rejects_duplicates(self):
        with self.assertRaises(ValueError):
            review({"devices":[device(),device()]},AS_OF,30)
        with self.assertRaises(ValueError):
            one(actions=[{"id":"a","status":"closed"}] * 2)

    def test_window_limits_and_sorting(self):
        with self.assertRaises(ValueError):
            review({"devices":[device()]},AS_OF,367)
        r = review({"devices":[device(id="z"),device(id="a",support_through="2026-12-13")]},AS_OF,0)
        self.assertEqual([x["id"] for x in r["devices"]],["a","z"])
        self.assertEqual(r["devices_with_findings"],0)

    def test_cli_report_and_attribution(self):
        p=subprocess.run([sys.executable,str(ENTRY),str(ENTRY.with_name("example.json")),"--as-of","2026-12-12"],text=True,capture_output=True)
        self.assertEqual(p.returncode,1)
        self.assertEqual(p.stderr.strip(),CREDIT)
        self.assertEqual(json.loads(p.stdout)["devices_with_findings"],1)

    def test_cli_rejects_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp,"bad.json")
            path.write_text('{"devices":[],"devices":[]}',encoding="utf-8")
            p=subprocess.run([sys.executable,str(ENTRY),str(path),"--as-of","2026-12-12"],text=True,capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,"")
        self.assertIn("duplicate JSON key",p.stderr)
