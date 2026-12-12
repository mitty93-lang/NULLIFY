# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import consent_replay as cr

ROOT = Path(__file__).parent
LEDGER = ROOT/"example-ledger.jsonl"
QUERIES = ROOT/"example-requests.json"
ASOF = "2026-12-12T00:00:00Z"

class ReplayTests(unittest.TestCase):
    def run_at(self, asof=ASOF, data=None, query=None):
        return cr.replay(LEDGER.read_bytes() if data is None else data,
                         QUERIES.read_bytes() if query is None else query, asof)

    def test_three_distinct_states(self):
        r = self.run_at()
        self.assertEqual(r["counts"], {"active":1,"no_record":1,"withdrawn":1})
        self.assertEqual([x["event_id"] for x in r["receipts"]], ["evt-2",None,"evt-3"])

    def test_regrant_at_inclusive_cutoff(self):
        self.assertEqual(self.run_at("2026-12-13T12:00:00Z")["receipts"][0]["event_id"], "evt-4")

    def test_before_any_event(self):
        self.assertEqual(self.run_at("2026-12-01T00:00:00Z")["counts"]["no_record"],3)

    def test_order_independence(self):
        ledger=LEDGER.read_bytes()
        r=self.run_at(data=b"\n".join(reversed(ledger.splitlines())))
        self.assertEqual(r["receipts"],self.run_at()["receipts"])
        self.assertNotEqual(r["ledger_sha256"],self.run_at()["ledger_sha256"])

    def test_identical_event_can_repeat(self):
        ledger=LEDGER.read_bytes()
        r=self.run_at(data=ledger+ledger.splitlines()[0]+b"\n")
        self.assertEqual(r["receipts"],self.run_at()["receipts"])

    def test_conflicting_event_id(self):
        ledger=LEDGER.read_bytes()
        with self.assertRaisesRegex(ValueError,"conflicting content"):
            self.run_at(data=ledger+ledger.splitlines()[0].replace(b'"grant"',b'"withdraw"')+b"\n")

    def test_tied_second_rejected(self):
        ledger=LEDGER.read_bytes()
        with self.assertRaisesRegex(ValueError,"same second"):
            self.run_at(data=ledger+ledger.splitlines()[0].replace(b'"evt-3"',b'"evt-x"')+b"\n")

    def test_empty_ledger(self):
        r=self.run_at(data=b""); self.assertEqual(r["counts"]["no_record"],3)

    def test_invalid_calendar_and_zone(self):
        for t in ("2026-02-30T00:00:00Z","2026-12-15T00:00:00+00:00"):
            with self.assertRaises(ValueError): self.run_at(t)

    def test_unexpected_fields_and_duplicate_keys(self):
        for b in (b'{"id":"a","id":"b"}', b'{"free_text":"unexpected"}'):
            with self.assertRaises(ValueError): self.run_at(data=b)

    def test_duplicate_query_rejected(self):
        q=json.loads(QUERIES.read_bytes()); q["requests"].append(q["requests"][0])
        with self.assertRaisesRegex(ValueError,"duplicate subject"):
            self.run_at(query=json.dumps(q).encode())

    def test_cli_and_hashes(self):
        cmd=[sys.executable,str(ROOT/"consent_replay.py"),str(LEDGER),"--requests",str(QUERIES),"--as-of"]
        r=subprocess.run(cmd+[ASOF],capture_output=True,check=True)
        self.assertIn(b"Adam Joseph Rivers",r.stderr)
        d=json.loads(r.stdout)
        self.assertEqual(d["ledger_sha256"],hashlib.sha256(LEDGER.read_bytes()).hexdigest())
        self.assertEqual(d["requests_sha256"],hashlib.sha256(QUERIES.read_bytes()).hexdigest())
        err=subprocess.run(cmd+["today"],capture_output=True)
        self.assertEqual((err.returncode,err.stdout),(2,b""))
