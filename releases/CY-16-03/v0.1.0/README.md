# EvidenceBinder v0.1.0

Build a repeatable evidence handoff from local files already reviewed for
an audit. EvidenceBinder checks each selected file against a trusted digest
before adding it to a ZIP with an index by control. It does not discover
files, access external records, or share the package.

**Catalogue:** CY-16-03 — Compliance automation and evidence collection  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP into a new folder and run:

    python evidence_binder.py example-manifest.json evidence.zip alpha.txt beta.txt

The command creates evidence.zip and prints its SHA-256. ZIP contents
include index.json and both example files under evidence/. Existing output
is never replaced. Exit 0 means a verified package was written; exit 2
means invalid input, a mismatch, or I/O failure.

## Inputs and guarantees

The JSON manifest has a bundle identifier and evidence rows, each with
name (plain basename), control (identifier), and sha256 (64 hex digits).
Pass one approved regular file per planned basename. Missing, extra,
duplicate, or mismatching files fail. The package stores exact bytes;
ZIP dates and entry order are stable. Repeating the same inputs produces
the same ZIP. Limits: 2 MB manifest, 1,000 entries, 32 MiB evidence total.

Verify evidence origin and sharing permission independently. A matching
digest proves equality to the supplied manifest, not authorship or
compliance. Keep packages private unless their recipients are authorized.
Public code makes packaging independently reproducible. Run
`python tests.py`, verify SHA256SUMS, and see LICENSE and NOTICE.
