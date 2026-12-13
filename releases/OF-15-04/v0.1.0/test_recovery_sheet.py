# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import recovery_sheet as tool

ROOT=Path(__file__).parent
EX=ROOT/"example-recovery.json"

class TestSheet(unittest.TestCase):
    def setUp(self):
        self.x=json.loads(EX.read_bytes())
        self.by_id={r["id"]:r for r in self.x["tasks"]}

    def make(self):
        return tool.plan(self.x)

    def test_parallel_and_dependency(self):
        r={a["id"]:a["start_minute"] for a in self.make()["scheduled"]}
        self.assertEqual(r,{"verify-backup":0,"verify-isolation":0,"restore-data":10,"app-smoke":50})

    def test_confined_approval_hold(self):
        r=self.make()["blocked"]
        self.assertEqual([x["id"] for x in r],["release-service","reopen-queue"])
        self.assertTrue(r[0]["holding_approval"])
        self.assertEqual(r[1]["blocked_by"],["release-service"])

    def test_release_gate(self):
        self.by_id["release-service"]["gate"]="ready"
        r=self.make()
        self.assertEqual(r["scheduled_horizon_minutes"],80)
        self.assertEqual(r["blocked"],[])

    def test_critical_path(self):
        r=self.make()
        self.assertEqual(r["one_longest_scheduled_path"],["verify-backup","restore-data","app-smoke"])
        self.assertEqual(r["scheduled_horizon_minutes"],65)

    def test_input_order_irrelevant(self):
        first=self.make()
        self.x["tasks"].reverse()
        self.by_id["app-smoke"]["depends_on"].reverse()
        self.assertEqual(first,self.make())

    def test_cycle(self):
        self.by_id["verify-backup"]["depends_on"]=["restore-data"]
        with self.assertRaisesRegex(ValueError,"cycle"):
            self.make()

    def test_unknown_prerequisite(self):
        self.by_id["verify-backup"]["depends_on"]=["unlisted"]
        with self.assertRaisesRegex(ValueError,"unknown"):
            self.make()

    def test_self_prerequisite(self):
        self.by_id["verify-backup"]["depends_on"]=["verify-backup"]
        with self.assertRaisesRegex(ValueError,"self prerequisite"):
            self.make()

    def test_no_available_tasks(self):
        for a in self.x["tasks"]:
            a["gate"]="hold"
        r=self.make()
        self.assertEqual((r["scheduled_horizon_minutes"],r["one_longest_scheduled_path"]),(0,[]))
        self.assertEqual(len(r["blocked"]),6)

    def test_duration_type(self):
        self.by_id["verify-backup"]["minutes"]=True
        with self.assertRaisesRegex(ValueError,"duration"):
            self.make()

    def test_cli_and_no_partial_failure(self):
        call=[sys.executable,str(ROOT/"recovery_sheet.py")]
        r=subprocess.run(call+[str(EX)],capture_output=True,check=True)
        self.assertIn(b"Adam Joseph Rivers",r.stderr)
        self.assertEqual(json.loads(r.stdout)["input_sha256"],hashlib.sha256(EX.read_bytes()).hexdigest())
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/"bad.json"; file.write_text('{"tasks":[],"tasks":[]}')
            bad=subprocess.run(call+[str(file)],capture_output=True)
            self.assertEqual((bad.returncode,bad.stdout),(2,b""))
