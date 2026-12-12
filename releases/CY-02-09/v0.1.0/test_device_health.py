# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from device_health import assess, load
ROOT = Path(__file__).resolve().parent
NOW = "2026-12-12T12:00:00Z"
RULES = {"required_true": ["disk_encrypted"], "max_age_hours": 24}


def record(timestamp=NOW, value=True):
    return {"id": "laptop-1", "observed_at": timestamp, "controls": {"disk_encrypted": value}}


class Tests(unittest.TestCase):
    def test_boundary_current(self):
        self.assertEqual(assess(RULES,[record("2026-12-11T12:00:00Z")],NOW)["totals"]["compliant"],1)

    def test_stale_failed_reading_is_not_current_failure(self):
        row=assess(RULES,[record("2026-12-11T11:59:59Z",False)],NOW)["devices"][0]
        self.assertEqual((row["freshness"],row["status"],row["reported_failed"]),
                         ("stale","needs_evidence",["disk_encrypted"]))

    def test_future_and_unknown_timestamps(self):
        for stamp,label in [("2026-12-12T12:00:01Z","future_timestamp"),(None,"missing_timestamp")]:
            with self.subTest(stamp=stamp):
                r=assess(RULES,[record(stamp)],NOW)["devices"][0]
                self.assertEqual((r["freshness"],r["status"]),(label,"needs_evidence"))

    def test_explicit_null_and_absent_field(self):
        for source in [record(value=None),{**record(),"controls":{}}]:
            r=assess(RULES,[source],NOW)["devices"][0]
            self.assertEqual(r["missing_controls"],["disk_encrypted"])
            self.assertEqual(r["status"],"needs_evidence")

    def test_duplicate_ids_invalid(self):
        with self.assertRaisesRegex(ValueError,"duplicate device ID"):
            assess(RULES,[record(),record()],NOW)

    def test_integer_is_not_boolean(self):
        with self.assertRaisesRegex(ValueError,"boolean or null"):
            assess(RULES,[record(value=1)],NOW)

    def test_policy_errors_are_not_silently_ignored(self):
        for p in [{"required_true":["disk_encripted"],"max_age_hours":24},
                  {"required_true":["disk_encrypted"],"max_age_hours":True},
                  {"required_true":[],"max_age_hours":24}]:
            with self.subTest(policy=p),self.assertRaises(ValueError):
                assess(p,[record()],NOW)

    def test_duplicate_json_fields_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"input.json")
            p.write_text('{"disk_encrypted":true,"disk_encrypted":false}',encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"duplicate JSON property"):
                load(p)

    def test_cli_mixed_results_and_attribution(self):
        args=[sys.executable,str(ROOT/"device_health.py"),"--policy",str(ROOT/"example-policy.json"),
              "--export",str(ROOT/"example-export.json"),"--as-of",NOW]
        r=subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(r.returncode,1,r.stderr)
        self.assertIn("Adam Joseph Rivers",r.stderr)
        report=json.loads(r.stdout)
        self.assertEqual(report["totals"],{"compliant":1,"noncompliant":1,"needs_evidence":1})
        self.assertEqual(report["devices"][1]["missing_controls"],["endpoint_protection"])

    def test_cli_success_and_invalid_utc(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"export.json")
            p.write_text(json.dumps([{**record(),"controls":dict.fromkeys(
                ("disk_encrypted","endpoint_protection","firewall_enabled"),True)}]),encoding="utf-8")
            cmd=[sys.executable,str(ROOT/"device_health.py"),"--policy",str(ROOT/"example-policy.json"),
                 "--export",str(p),"--as-of"]
            y=subprocess.run([*cmd,NOW],capture_output=True,text=True)
            self.assertEqual(y.returncode,0,y.stderr)
            r=subprocess.run([*cmd,"2026-12-12"],capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout),(2,""))
