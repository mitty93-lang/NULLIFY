# EscalationClock

Validate an incident exercise against a declared role map and acknowledgement deadlines. `python escalation_clock.py plan.json` (Python 3.10+) checks primary/fallback succession against recorded elapsed seconds and creates a remediation queue. `python workflow.py` demonstrates an isolated drill including fallback and late receipts. `python tests.py` runs unit tests. Exit 0 ready, 1 gaps, 2 invalid. No alerts, account lookups or infrastructure calls.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
