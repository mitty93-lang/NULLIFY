# QueueBlueprint v0.1.0

Before deploying a SOC case-routing change, replay owner-approved cases against the previous and proposed configuration. Check queue, escalation group, and the deadline computed from the case opening time. Every added, removed, or modified exact category/severity route requires an exercise. The report is evidence for a proposed change and records its external approval reference without treating it as authenticated approval.

Run `python QueueBlueprint.py previous.json candidate.json cases.json` with Python 3.10+. The fictional example validates a 15-minute deadline crossing midnight in UTC; use held.json in place of candidate.json to exercise bad routing and an untested new route. Requirements are supplied independently via cases.json. Correct the proposed policy, document approvals in your source system and rerun. Exit 0 means verified replay, 1 hold, 2 invalid input. Exact routes only; no wildcard matching or execution of playbooks. Run `python workflow.py` from clean extraction.

Initial offline policy-replay coverage for OF-12-04. Does not open, route or change real cases or connect to a SOC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
