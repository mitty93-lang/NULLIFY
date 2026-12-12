# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fleet_certificates import audit,load

HERE=Path(__file__).resolve().parent
NOW="2026-12-12T12:00:00Z"
START="2026-01-01T12:00:00Z"
END="2027-12-12T12:00:00Z"


def row(name,cert="a",key="b",start=START,end=END):
    return dict(device_id=name,certificate_sha256=cert*64,spki_sha256=key*64,not_before=start,not_after=end)


def roster(*devices):
    return dict(schema="nullify.iot-roster.v1",devices=list(devices))


def export(*rows):
    return dict(schema="nullify.public-certificates.v1",certificates=list(rows))


class Tests(unittest.TestCase):
    def test_current_identity_passes(self):
        self.assertTrue(audit(roster("a"),export(row("a")),NOW,30)["passed"])

    def test_missing_future_expired_and_unrostered(self):
        d=audit(roster("a","b","c"),export(row("a",end=NOW),row("b","c","d",start="2027-01-01T00:00:00Z"),
                                                row("x","e","f")),NOW,30)
        self.assertEqual(d["missing_current"],["a","b","c"])
        self.assertEqual(d["unrostered"],["x"])

    def test_shared_cert_and_public_key(self):
        d=audit(roster("a","b","c"),export(row("a"),row("b"),row("c","c","b")),NOW,30)
        self.assertEqual(d["shared_current_certificate"],{"a"*64:["a","b"]})
        self.assertEqual(d["shared_current_public_key"],{"b"*64:["a","b","c"]})

    def test_same_device_key_rollover_is_not_cross_device_share(self):
        r=row("a",end=NOW)
        d=audit(roster("a","b"),export(r,row("a","c","b"),r,row("b","d","e")),NOW,30)
        self.assertEqual(d["shared_current_public_key"],{})
        self.assertEqual(len(d["devices"][0]["certificates"]),2)
        self.assertTrue(d["passed"])

    def test_inclusive_start_and_renewal_window(self):
        d=audit(roster("a"),export(row("a",start=NOW,end="2026-12-13T12:00:00Z")),NOW,1)
        self.assertEqual(d["expiring_certificates"],1)
        self.assertFalse(d["passed"])

    def test_conflicting_metadata(self):
        with self.assertRaisesRegex(ValueError,"conflicting metadata"):
            audit(roster("a","b"),export(row("a"),row("b",key="c")),NOW,30)

    def test_invalid_values_and_roster(self):
        for r,x in [(roster("a","a"),export()),(roster(),export()),
                    (roster("a"),export(row("a",cert="g"))),
                    (roster("a"),export({**row("a"),"unexpected":"value"}))]:
            with self.subTest(r=r,x=x),self.assertRaises(ValueError):
                audit(r,x,NOW,30)

    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp,"x.json");p.write_text('{"schema":"a","schema":"b"}',encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"duplicate JSON"):
                load(p)

    def test_cli(self):
        cmd=[sys.executable,str(HERE/"fleet_certificates.py"),"--roster",str(HERE/"example-roster.json"),
             "--export",str(HERE/"example-export.json"),"--as-of",NOW]
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,1,r.stderr)
        self.assertEqual(json.loads(r.stdout)["missing_current"],["device-b"])
        self.assertIn("Adam Joseph Rivers",r.stderr)

    def test_cli_malformed_timestamp_no_partial_report(self):
        r=subprocess.run([sys.executable,str(HERE/"fleet_certificates.py"),"--roster",str(HERE/"example-roster.json"),
             "--export",str(HERE/"example-export.json"),"--as-of","2026-12-12"],capture_output=True,text=True)
        self.assertEqual((r.returncode,r.stdout),(2,""))
