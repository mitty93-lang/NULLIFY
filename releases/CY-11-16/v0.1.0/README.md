# GrantBoundary v0.1.0

GrantBoundary helps data platform owners check whether exported database or
dataset access grants still have an active approval. It reconciles records
offline and produces a decision queue before an access review or revocation.
It never connects to an identity provider or database and changes no grants.

**Catalogue:** CY-11-16 — Data access governance and audit  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Run it

Requires Python 3.11 or later, standard library only.

    python grant_boundary.py example.json --as-of 2026-12-13T11:15:00Z
    python grant_boundary.py example.json --as-of 2026-12-13T11:15:00Z --format csv --fail-on-findings

Use a JSON object with grants and approvals arrays. Each record requires a
unique id within its array, plus subject, resource and role (read, write,
admin). Identifiers preserve case. Approvals also require from and until in
UTC format YYYY-MM-DDTHH:MM:SSZ; the start is inclusive and end exclusive.
Matching uses exact subject, resource and role; flatten inherited or nested
grants upstream. The program does not grant permission based on a higher
role or infer a wildcard. Input is bounded to 16 MB, 100,000 records in
either array, and 1,000 approval rows per subject/resource/role. Export
only records required for the review; outputs retain subject identifiers.

## Use the findings

Covered records have one active approval. Overlapping approvals warrant
reconciliation with approvers. Unapproved, expired, not-yet-valid and
between-approval grants warrant review with the data owner. Rows needing
action appear first, sorted by record ID. JSON contains counts and per-row
results; CSV provides the same row detail. Exit 2 denotes malformed or
unreadable input, exit 1 denotes findings when --fail-on-findings is
enabled, and exit 0 denotes a successful run otherwise.

Use it in data governance, least-privilege operations, and periodic
access recertification. Open source lets teams inspect which approvals
count and reproduce exactly how a finding was decided before taking
action. This release covers export reconciliation; it does not model
cloud IAM policy semantics or provision, revoke, or certify access.

## Verify

Check the bundled SHA256SUMS, then run:

    python tests.py

See LICENSE and NOTICE for attribution and distribution terms.
