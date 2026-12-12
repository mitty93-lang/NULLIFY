# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from recovery_review import CREDIT, MAX_BYTES, review

CLI = Path(__file__).with_name("recovery_review.py")


def row(key, deps=(), duration=10, rto=100, **extra):
    return dict(id=key, depends_on=list(deps), duration_min=duration, rto_min=rto, **extra)


def results(*rows):
    return {r["id"]: r for r in review({"services": list(rows)})["services"]}


class ReviewTests(unittest.TestCase):
    def test_parallel_prerequisites(self):
        r = results(row("app",["db","id"]), row("db",duration=40), row("id",duration=20))
        self.assertEqual(r["app"]["earliest_finish_min"], 50)
        self.assertEqual(r["app"]["findings"], [])

    def test_impossible_rto(self):
        r = results(row("app",["db"],rto=25),row("db",duration=20))
        self.assertIn("rto_impossible_with_declared_durations",r["app"]["findings"])

    def test_planned_delay_propagates(self):
        r = results(row("app",["db"],rto=35,planned_start_min=15),row("db",planned_start_min=30))
        self.assertEqual(r["app"]["effective_finish_min"],50)
        self.assertEqual(r["app"]["findings"], ["planned_start_before_dependency_finishes","planned_recovery_misses_rto"])

    def test_missing_dependency_propagates(self):
        r = results(row("app",["db"]),row("db",["missing"]),row("other"))
        self.assertEqual(r["db"]["missing_dependencies"],["missing"])
        self.assertEqual(r["app"]["findings"],["upstream_dependency_missing"])
        self.assertEqual(r["other"]["findings"],[])

    def test_cycle_and_dependents(self):
        r = results(row("a",["b"]),row("b",["a"]),row("downstream",["a"]),row("independent"))
        self.assertTrue(all(r[k]["findings"] == ["dependency_cycle_or_downstream_of_cycle"] for k in ("a","b","downstream")))
        self.assertEqual(r["independent"]["earliest_finish_min"],10)

    def test_self_cycle(self):
        self.assertEqual(results(row("a",["a"]))["a"]["findings"],["dependency_cycle_or_downstream_of_cycle"])

    def test_bad_inputs(self):
        for rows in [(row("a"),row("a")), (row("a",["b","b"]),), (row("a",duration=True),), (row("a",rto=0),), (row("a",planned_start_min=None),)]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                results(*rows)

    def test_long_chain(self):
        r = results(row("s0"), *(row(f"s{i}",[f"s{i-1}"],rto=20000) for i in range(1,1200)))
        self.assertEqual(r["s1199"]["earliest_finish_min"],12000)

    def run_cli(self, content):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp,"plan.json")
            path.write_text(content,encoding="utf-8")
            return subprocess.run([sys.executable,str(CLI),str(path)],capture_output=True,text=True)

    def test_cli_valid(self):
        p = self.run_cli(json.dumps({"services":[row("a")]}))
        self.assertEqual(p.returncode,0)
        self.assertEqual(p.stderr.strip(),CREDIT)
        self.assertEqual(json.loads(p.stdout)["services_with_findings"],0)

    def test_cli_findings(self):
        p = subprocess.run([sys.executable,str(CLI),str(CLI.with_name("example.json"))],capture_output=True,text=True)
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["services_with_findings"],1)

    def test_cli_rejects_duplicate_json_and_oversize(self):
        for content in ('{"services":[],"services":[]}', " " * (MAX_BYTES+1), '{"services":NaN}'):
            with self.subTest(length=len(content)):
                p = self.run_cli(content)
                self.assertEqual(p.returncode,2)
                self.assertEqual(p.stdout,"")
                self.assertIn("invalid plan:",p.stderr)
