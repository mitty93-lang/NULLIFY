# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from event_window import events,read_rules,rules,run

ROOT=Path(__file__).resolve().parent


class Window(unittest.TestCase):
    def setUp(self):
        self.rules=read_rules(ROOT/"example-rules.json")
        self.events=list(events(ROOT/"example-events.jsonl"))

    def test_crossing_and_rearm(self):
        self.assertEqual([x["trigger_event"] for x in run(self.rules,self.events)],["event-3","event-6"])

    def test_inclusive_window(self):
        self.assertEqual(run(self.rules,self.events)[0]["matching_events"],["event-1","event-3"])

    def test_group_isolation(self):
        self.assertFalse(run(self.rules,self.events[:2]))

    def test_non_matching_event_ignored(self):
        self.assertNotIn("event-4",{i for row in run(self.rules,self.events) for i in row["matching_events"]})

    def test_no_repeat_while_still_above_threshold(self):
        e={**self.events[2],"id":"extra"};self.events.insert(3,e)
        self.assertEqual(len(run(self.rules,self.events)),2)

    def test_exact_window_cutoff(self):
        self.events[2]["ts"]="2026-12-12T18:01:00.000001Z"
        self.assertEqual([x["trigger_event"] for x in run(self.rules,self.events)],["event-6"])

    def test_boolean_not_equal_to_integer(self):
        r=rules([{"id":"typed","field":"state","equals":1,"group_by":"site","threshold":1,"window_seconds":1,"severity":"low"}])
        self.events[0]["fields"]["state"]=True
        self.assertFalse(run(r,self.events[:1]))

    def test_event_order_rejected(self):
        with self.assertRaisesRegex(ValueError,"unsorted"):run(self.rules,reversed(self.events))

    def test_reused_event_id_rejected(self):
        self.events[-1]["id"]="event-1"
        with self.assertRaisesRegex(ValueError,"duplicate"):run(self.rules,self.events)

    def test_unbounded_rule_rejected(self):
        r=json.loads((ROOT/"example-rules.json").read_bytes());r[0]["window_seconds"]=86401
        with self.assertRaises(ValueError):rules(r)

    def test_buffer_budget(self):
        with patch("event_window.MAX_BUFFERED",1), self.assertRaisesRegex(ValueError,"states|buffered"):
            run(self.rules,self.events)

    def test_cli_has_no_partial_alerts_on_error(self):
        cmd=[sys.executable,str(ROOT/"event_window.py"),str(ROOT/"example-rules.json")]
        a=subprocess.run(cmd+[str(ROOT/"example-events.jsonl")],capture_output=True,check=True,text=True)
        self.assertEqual(len(a.stdout.splitlines()),2)
        self.assertIn("Adam Joseph Rivers",a.stderr)
        self.assertNotIn("branch-a",a.stdout)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"bad.jsonl")
            p.write_text((ROOT/"example-events.jsonl").read_text()+"bad\n")
            b=subprocess.run(cmd+[str(p)],capture_output=True,text=True)
            self.assertEqual((b.returncode,b.stdout),(2,""))
