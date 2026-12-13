# VaultLift v0.1.0

See what can leave a recovery clean room and what must stay on hold.
VaultLift compares a restore manifest with trusted inventory and verifies
that prerequisite records qualified first. It never touches a vault or
reconnects workloads.

**Catalogue:** CY-15-08 — Cyber recovery vaults and clean-room recovery  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python vault_lift.py example.json

The example marks data ready, holds the application pending validation,
and holds the edge component because the application isn't ready. Output
is JSON. Exit 1 means at least one hold or unapproved restore, exit 2 means
invalid input, and exit 0 means there are no holds. Use --report-only to
return 0 for valid reports despite holds, or give - instead of a filename
to read stdin.

## Input and operation

Supply approved and restored arrays in one object. Approved rows have
id, sha256, and dependencies (approved IDs that must qualify first).
Restored rows have id, sha256 and validation (passed, failed, or pending).
Use digests and validation results from your own authorized restore
workflow. VaultLift checks supplied evidence; it does not hash restored
files or establish that they are free of malware.

Unknown edges, cycles, duplicate IDs and invalid digests reject the
input. The dependency order lists only items with matching digests,
passing validation and no held prerequisite. Output identifies missing
restores, changed digests, validation problems, and dependency blocks
without disclosing file paths or contents apart from supplied IDs.
Limits: 24 MB, 50,000 rows in either array and 100 dependencies per row.

Use it during a recovery exercise or before approving a restore wave.
Public code lets recovery operators independently reproduce the handoff.
Run `python tests.py` and verify SHA256SUMS. See LICENSE and NOTICE.
