# NoticeReady v0.1.0

See which notification tasks lack evidence or approval and which have
passed the deadline your response team entered. NoticeReady prepares an
internal handoff from local metadata. It sends nothing and does not
determine who must be notified or when.

**Catalogue:** CY-15-11 — Breach notification and response support  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python notice_ready.py example.json --as-of 2026-12-13T22:26:39Z --fail-on-overdue

The example has one overdue task with missing evidence. Exit 1 means
the optional gate found an overdue undelivered task. Invalid input exits
2. A valid report otherwise exits 0. Use - as filename for stdin.

## Input and results

Provide incident and tasks. Each task has id, audience, owner, deadline,
required_evidence, evidence, approval, and delivered_at. Use opaque
identifiers only, no recipient addresses or incident details. Times
are explicit UTC YYYY-MM-DDTHH:MM:SSZ. Evidence lists contain approved
opaque references. Approval is null or a by/when object; delivered_at
is null or a recorded delivery timestamp. Use deadlines verified by your
response lead; no jurisdiction or statutory deadlines are embedded.

A task with all evidence needs approval before it is ready. A recorded
delivery must follow its approval and have all required evidence listed.
The tool checks record consistency, not whether those records are authentic
or delivery actually occurred. At the deadline itself the task is not yet
late. Limits: 12 MB, 20,000 tasks and 100 references per evidence list.

Public code makes deadline and readiness calculations auditable.
Run `python tests.py`, verify SHA256SUMS, and see LICENSE and NOTICE.
