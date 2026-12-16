# DisclosureClock v0.1.0

Reconcile saved administrative security disclosure cases against channel-specific acknowledgment and triage deadlines. The queue identifies the current owner and due milestones. A case cannot advance to recorded closure without a coordination approval reference. Late milestones remain visible after closure.

Run `python DisclosureClock.py policy.json closed.json --as-of 2026-12-16` with Python 3.10+. Use held.json to see overdue triage. The examples use fictional opaque references; do not supply weakness details, raw submissions, contact details, or authentication material. Calendar-day windows start on receipt. Exit 0 no open actions (historical lateness can remain), 1 follow-up, 2 invalid evidence. Run `python workflow.py` from clean extraction.

Initial offline coordination for OF-21-05. It does not accept reports, test vulnerabilities, notify parties, publish disclosures or validate whether a recorded approval was genuine. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
