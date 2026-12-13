# KeyCycle v0.1.0

Find vault keys that need rotation or lack a rotation record. KeyCycle uses
local inventory metadata to build an owned rotation queue. It never
accesses a vault or HSM, handles keys, or changes a rotation schedule.

**Catalogue:** CY-11-06 — Key management, vaults and hardware security modules  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python key_cycle.py example.json --as-of 2026-12-13 --fail-on-gaps

The example shows a key three days overdue. The optional gate exits 1 on
overdue keys, missing rotation dates, or unmapped active policies. A valid
report otherwise exits 0 and invalid input exits 2. Use - for stdin.

## Inputs and results

Supply policies and inventory arrays. Each policy has id, max_days
(1–3,650), and warning_days (0 through max_days). Each inventory row
has vault, key, owner, policy, state (active or retired) and rotated
(last rotation date YYYY-MM-DD or null). Use opaque labels and do not put
key material, certificates or credentials in the export.

Rotation is due on the last rotation date plus max_days. The due date
counts as due soon, and the next day is overdue. Report rows are sorted
by status and due date. The report identifies each active key needing
attention without interpreting vault-specific behavior. Limits: 16 MB
and 50,000 rows per input array.

Use it during security operations handoffs or vault inventory reviews.
Public code makes the deadline procedure auditable. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
