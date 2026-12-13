# ReleaseSieve v0.1.0

Check proposed outbound transfers against your organization's data
handling rules before release. ReleaseSieve uses metadata that your
team already classified. It never opens files, reads an email, sends
documents or changes a system.

**Catalogue:** CY-11-03 — Data loss prevention (DLP)  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python release_sieve.py example.json --as-of 2026-12-13

The example holds a confidential transfer on a route that allows
internal data only. A hold exits 1, invalid input exits 2, and a valid
release decision without holds exits 0. Use --report-only to keep valid
reports at exit 0. Use - as filename to read stdin.

## Input and decisions

Supply routes, transfers and exceptions. A route has destination,
channel and max_classification. A transfer has id, destination, channel
and classification. Classifications increase from public to internal
to confidential to restricted. Unknown route pairs always hold.

Exceptions must match one known transfer exactly: transfer (ID),
destination, channel, classification, through (inclusive YYYY-MM-DD)
and approved_by. Expired exceptions do not grant release. Authenticate
approvals upstream; a supplied approver ID is not a signature.
No payload fields are accepted. Limits: 16 MB and 100,000 rows in each
array. This checker produces a decision for your workflow, not an active
network or application block.

Public code makes the decisions auditable. Run `python tests.py`, verify
SHA256SUMS, and see LICENSE and NOTICE.
