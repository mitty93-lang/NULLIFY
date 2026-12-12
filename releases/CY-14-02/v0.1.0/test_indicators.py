# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from indicators import load, normalized, reconcile

HERE=Path(__file__).resolve().parent
NOW="2026-12-12T12:00:00Z"
BEGIN="2026-12-11T12:00:00Z"
END="2026-12-13T12:00:00Z"


def record(value="EXAMPLE.INVALID.",kind="domain",observed=BEGIN,until=END):
    return dict(kind=kind,value=value,observed_at=observed,expires_at=until)


def feed(source,*rows):
    return dict(schema="nullify.indicator-feed.v1",source=source,indicators=list(rows))


class Tests(unittest.TestCase):
    def test_merge_respects_independent_source_expiry(self):
        x=reconcile([feed("A",record(until=NOW)),feed("B",record(value="example.invalid"))],NOW)
        row=x["indicators"][0]
        self.assertEqual(row["value"],"example.invalid")
        self.assertTrue(row["active"])
        self.assertEqual([e["status"] for e in row["evidence"]],["expired","active"])

    def test_time_boundaries_and_utc(self):
        r=reconcile([feed("A",record(observed=NOW),record("early.invalid",until=NOW),
                          record("later.invalid",observed="2026-12-12T12:00:01Z"))],NOW)
        self.assertEqual([e["evidence"][0]["status"] for e in r["indicators"]],["expired","active","future"])
        for s in ("2026-12-12", "2026-02-30T12:00:00Z"):
            with self.subTest(s=s),self.assertRaises(ValueError):
                reconcile([feed("A")],s)

    def test_ipv6_and_hash_normalization(self):
        self.assertEqual(normalized("ip","2001:0db8:0:0:0:0:0:1"),"2001:db8::1")
        self.assertEqual(normalized("sha256","A"*64),"a"*64)

    def test_inactive_does_not_promote_future_source_claim(self):
        x=reconcile([feed("A",record(until=NOW)),feed("B",record(observed="2026-12-12T12:00:01Z"))],NOW)
        self.assertFalse(x["indicators"][0]["active"])

    def test_exact_duplicate_source_record_deduplicates(self):
        r=record()
        x=reconcile([feed("A",r,r)],NOW)
        self.assertEqual(len(x["indicators"][0]["evidence"]),1)
        self.assertEqual(x["totals"]["input_records"],2)

    def test_deterministic_order(self):
        a=feed("A",record(),record(value="another.invalid"))
        b=feed("B",record())
        self.assertEqual(reconcile([a,b],NOW),reconcile([b,a],NOW))

    def test_reject_invalid_or_ambiguous_iocs(self):
        for pair in (("ip","fe80::1%6"),("ip","192.0.2.0/24"),("domain","*.example.invalid"),
                     ("domain","192.0.2.1"),("domain","https://example.invalid"),("sha256","a"*63)):
            with self.subTest(pair=pair),self.assertRaises(ValueError):
                normalized(*pair)

    def test_reject_duplicate_source_and_nonpositive_window(self):
        with self.assertRaisesRegex(ValueError,"duplicate feed source"):
            reconcile([feed("A"),feed("A")],NOW)
        with self.assertRaisesRegex(ValueError,"must be after"):
            reconcile([feed("A",record(until=BEGIN))],NOW)

    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"feed.json");p.write_text('{"source":"A","source":"B"}',encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"duplicate JSON"):
                load(p)

    def test_actual_cli(self):
        cmd=[sys.executable,str(HERE/"indicators.py"),"--as-of",NOW,str(HERE/"example-feed-a.json"),str(HERE/"example-feed-b.json")]
        r=subprocess.run(cmd,capture_output=True,text=True,check=True)
        self.assertIn("Adam Joseph Rivers",r.stderr)
        self.assertEqual(json.loads(r.stdout)["totals"],{"input_records":4,"unique_indicators":3,
                         "active_indicators":2,"inactive_indicators":1})
        bad=subprocess.run([*cmd[:-1],str(HERE/"example-feed-a.json")],capture_output=True,text=True)
        self.assertEqual((bad.returncode,bad.stdout),(2,""))
