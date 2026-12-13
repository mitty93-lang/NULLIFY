# CaseRelay v0.1.0

See which abuse reports still need an owner, acknowledgment, or escalation.
CaseRelay formats a handoff from redacted local report records and your own
routing deadlines. It never reads report content or contacts anyone.

**Catalogue:** CY-05-09 — Abuse reporting and trust-and-safety operations  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python case_relay.py example.json --as-of 2026-12-13T16:56:39Z --fail-on-escalation

The example shows one unassigned report eligible for escalation. Exit 1
means the optional gate found an escalation; exit 2 means invalid input.
Other valid reports return 0. Use - as filename to accept stdin.

## Input and results

Supply policy and cases arrays. A policy row has category, owner,
acknowledgement_minutes and escalation_minutes (1–43,200 minutes,
with escalation no earlier than acknowledgment). A case row has id,
category, received, state, assignee and acknowledged. States are new,
assigned and closed. IDs must be opaque; do not include reporter names or
report content. Times are YYYY-MM-DDTHH:MM:SSZ; the assignee and
acknowledgment can be null if not known. Closed records require a
recorded acknowledgment.

Reports without rules are unrouted. The check distinguishes overdue
acknowledgment from currently actionable escalation. An active,
unacknowledged case reaches escalation at the configured boundary.
Limits: 16 MB, 50,000 entries per array. Operators retain responsibility
for triage and policy decisions. Public code makes deadline calculations
auditable. Run `python tests.py`, verify SHA256SUMS and see LICENSE
and NOTICE.
