# ShareEnvelope v0.1.0

Prepare a sector advisory handoff containing only the fields approved for
its audience. ShareEnvelope processes a local set of pre-reviewed notes,
checks audience and expiry, and produces a local package. It sends nothing.

**Catalogue:** CY-14-03 — Information-sharing and sector exchanges  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python share_envelope.py example.json --audience partner --as-of 2026-12-13

The partner package contains a title and no internal summary. Run with
--validation-report to produce a separate operator-only count report.
Use - as filename for stdin. Exit 0 denotes a valid package, even if
empty, and exit 2 denotes invalid input.

## Inputs and results

Supply audiences and advisories arrays. Each audience has id and fields,
a nonempty list chosen from title, summary and recommended_action. Each
advisory has id, expires (YYYY-MM-DD, inclusive), approved (boolean),
audiences (known IDs), and content containing approved text fields.
Labels are exact, and duplicate IDs are excluded by rejecting the input.
Limits are 16 MB, 20,000 rows per array, 100 audiences per advisory, and
2,000 printable characters per field.

The package includes only approved, in-scope, unexpired records and
allowed fields. Notes with no publishable fields are omitted. The
operator report counts exclusions without mixing that metadata into
the recipient package. Review text for confidential information before
marking it approved; this tool does not redact free text or set a
sharing classification. Public code lets partners inspect the rules.
Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
