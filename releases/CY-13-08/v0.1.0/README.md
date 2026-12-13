# CoverageProof v0.1.0

Find where a required security control lacks a recent passing check.
CoverageProof matches an offline validation export to your asset and
control requirements. It runs no checks against systems itself.

**Catalogue:** CY-13-08 — Security control coverage and validation  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python coverage_proof.py example.json --as-of 2026-12-13 --fail-on-gaps

The example reports one covered asset/control and one missing receipt.
The optional gate exits 1 on gaps or out-of-scope receipts. Invalid input
exits 2. Other valid reports exit 0. Use - as filename to read stdin.

## Input and output

Supply requirements and receipts arrays. Requirements contain asset,
control, owner and max_age_days (integer 0–3,650). Receipts contain id,
asset, control, observed (YYYY-MM-DD), result (pass, fail or not_run),
and a SHA-256 hex digest that references evidence verified separately.
Join keys are exact. The latest date wins; different results or digests
for that date cause a conflicting result. Beyond the declared age
limit the receipt is stale, even if it previously passed.

The output lists outdated, missing, failed, not-run and conflicting
evidence before passing rows. Unscoped receipts are reported separately.
This does not authenticate the supplied evidence or certify a control.
Limits: 24 MB and 100,000 rows per array. Use it for periodic assurance
reviews and identify which checks must be repeated. Public code makes
the decisions reproducible. Run `python tests.py`, verify SHA256SUMS
and see LICENSE and NOTICE.
