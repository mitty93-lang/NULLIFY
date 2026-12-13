# ReviewRoute v0.1.0

See if a code change has the independent security reviews its paths
require. ReviewRoute compares a local changed-file list and approval
export with your routing rules. It does not open files or contact Git.

**Catalogue:** CY-08-07 — Secure code review tooling  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python review_route.py example.json

The sample reports that the security team needs one more independent
review. Exit 1 means the change is not ready; exit 2 means invalid input.
Use --report-only to return 0 for valid reports regardless of readiness,
or - as filename to read stdin.

## Inputs and policy

Supply revision, author, changes, rules and approvals. Changes are
normalized relative paths. Each rule has prefix, team and approvals
(minimum independent approvals, 1–20). Prefixes are exact path segments,
not globs. The longest matching prefix wins. ReviewRoute groups changed
files by team and applies that team's highest requirement. Unmapped
paths or an empty change list prevent readiness.

Approval rows have revision, team and reviewer. Only approvals for the
same revision count. The author cannot approve their own change. Multiple
records from one reviewer count once per declared team. Verify reviewer
identity and team membership upstream. Limits: 12 MB, 20,000 changes or
approval records, and 10,000 rules.

Use it for pre-merge reviews where exported approvals need a transparent
decision. Public code makes the routing and counting rules reproducible.
Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
