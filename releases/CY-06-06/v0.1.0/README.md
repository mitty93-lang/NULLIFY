# ReportCluster v0.1.0

Group repeat phishing reports and see which recipients still need mailbox
review. This offline tool uses fingerprints and outcomes that your incident
team has already exported. It never reads mailboxes, follows links, or
removes messages.

**Catalogue:** CY-06-06 — Phishing reporting, triage and mailbox cleanup  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python report_cluster.py example.json --fail-pending

The bundled example groups three reports and lists one recipient who still
needs review. Add --fail-pending for exit 1 when the report has pending
recipients; otherwise a valid report exits 0. Invalid input exits 2.
Use - as the filename to read stdin.

## Input and workflow

Provide reports and window_minutes in a JSON object. Each report requires
id, recipient, fingerprint, when, and state. Use unique report IDs and
sanitized, stable recipient identifiers. A fingerprint is a 64-character
SHA-256 hex digest from a consistent authorized triage process. The tool
does not decide whether mail is phishing or compute a fingerprint from it.
Times are UTC YYYY-MM-DDTHH:MM:SSZ. State can be pending, reviewed, or
removed. Record removed only after authorized cleanup has happened.

A cluster starts at its earliest report and accepts matching fingerprints
until that fixed window closes. The latest report per recipient supplies
the current state inside its cluster; report IDs break timestamp ties.
Separate clusters stay separate even for the same recipient. Output lists
all encountered report IDs plus pending recipients and which report
supplied their latest state. Limits: 24 MB, 100,000 reports, and windows
from one minute to 24 hours.

Use it to hand off manual investigation or verify cleanup exports. Public
code enables independent review of clustering and status rules. Run
`python tests.py` and check SHA256SUMS, LICENSE and NOTICE.
