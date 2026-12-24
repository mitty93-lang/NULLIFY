# NULLIFY Vendor Review Workbench v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

**Catalogue OF-16-06 — Third-party cyber due diligence.**

A complete local due-diligence workbench for a procurement or risk team reviewing supplier evidence it already has. Register a frozen scoring policy, submit versioned evidence packets, inspect coverage and unresolved controls, create a printable review, and record an explicitly reviewed internal disposition. Three unchanged NULLIFY engines run together: CovenantReview checks controls and dated exceptions; VendorGrade measures freshness and coverage; ProcureWeave computes evidence-bounded score intervals and mandatory gates.

All input is operator-supplied, fictional/opaque in the supplied examples. The workbench does not connect to suppliers, discover systems, collect personal data, sign agreements, make purchases, or verify real vendor assertions. A recorded advance is permission for further internal review only.

## Install and run

Python 3.11+ standard library, SQLite support, ordinary writable local workspace. Extract the archive; run these commands from its root. The database and report directory must be new. This corrected workspace uses schema v2 to retain the complete historical review bytes. The earlier private schema v1 lacks those bindings and is refused; retain its original file and report snapshots separately. The application does not fabricate a migration or rewrite old decisions.

```sh
python -B vendor_workbench.py init work.db examples/policy.json
python -B vendor_workbench.py submit work.db examples/alpha.json
python -B vendor_workbench.py submit work.db examples/beta.json
python -B vendor_workbench.py submit work.db examples/gamma.json
python -B vendor_workbench.py review work.db --as-of 2026-12-24 report
python -B vendor_workbench.py verify work.db report
```

Open `report/report.html` locally and print as needed. `summary.csv` contains the vendor-level comparison and `review.json` contains the detailed native outputs, each packet hash, policy hash and as-of date. The example reports three fictional offers; only Offer-A is eligible for further review. Offer-A's exact score band is 69–89 and fresh evidence coverage is 80%. Offer-B has a valid dated covenant exception but remains blocked by the independent mandatory score minimum; Offer-C lacks mandatory evidence.

To explicitly record a reviewed disposition, copy the exact review SHA-256 returned by verify:

```sh
python -B vendor_workbench.py decide work.db report Offer-A advance_review REVIEW_SHA256
python -B vendor_workbench.py decide work.db report Offer-B defer REVIEW_SHA256
python -B vendor_workbench.py history work.db
```

Use the actual checksum in place of REVIEW_SHA256. Mandatory held offers cannot advance; a defer is permitted. The review and both presentation files must match a current deterministic replay, and a second decision for the same vendor and same review is rejected. The review digest binds bytes and the declared decision context; it does not authenticate a reviewer or prove evidence authenticity.

## Data model

- Policy: `policy_id`, `criteria` (1–64). Every criterion declares `id`, `owner` (opaque team label), integer `weight` 1–1000, integer `minimum` 0–100, boolean `required`, integer `max_age_days` 0–3650, boolean `permits_exception`. At least one mandatory criterion. The policy remains frozen.
- Packet: `vendor` (opaque ID), `revision` (starts at 1, next revision exactly +1), `evidence`, `exceptions`. Evidence contains `criterion`, `observed` (ISO day), `score` (0–100), `receipt` (opaque ID). Exception contains `criterion`, `approver` (opaque team label), `expires` (ISO day), `reference`. No contract content, personal identifiers or secrets. Each criterion appears at most once in each packet array.
- Revisions: submit a full replacement packet with a new sequential revision; prior packets remain immutable within the application. Every operation checks canonical bytes, exact row identity, contiguous revision order and SHA-256 for **every** packet, including older revisions, before reading, submitting, reviewing, verifying or recording decisions.
- As-of date: supplied explicitly to assess freshness and dated exceptions. Future evidence is invalid. This is an as-of assessment, not a claim of current facts.
- Mandatory gates: only fresh evidence is forwarded to ProcureWeave. Missing or stale weight keeps its full uncertainty interval; it is never treated as a favorable score. CovenantReview sees all declared requirements and evidence, including stale data. A fresh failed control may be excepted only under its native conditions. This never overrides ProcureWeave's required minimum.
- Reports: each review is deterministic and contains the three native outputs. Advance requires native procurement eligibility and no unresolved mandatory covenant control. Optional control gaps remain visible. There is no automatic vendor selection.
- Decisions: exact reviewed SHA, packet digest, revision, declared date and disposition are stored in SQLite using a unique vendor/review key. The full canonical review JSON is also retained by digest in a historical snapshot table. Every history read and current verification validates both row and body types/identity, packet digest, portfolio revision bindings, historical native replay, and allowed disposition. A changed packet makes a prior review artifact stale for a new decision, while previously recorded decisions remain verifiable against their original packet versions. A mismatched older packet, review or decision stops the operation without emitting a partially trusted history.

## Architecture

```
frozen policy + versioned opaque evidence packets
             |            SQLite history
             v
    current revision + exact as-of date
             |
    +--------+-----------+----------------+
    | CovenantReview     VendorGrade      ProcureWeave
    | controls/exceptions freshness       required gates/score bounds
    +--------+-----------+----------------+
             |
    review JSON + report HTML + CSV
             |
    exact current replay + operator digest
             |
       explicit advance/defer record
```

SQLite transactions serialize local writers; generated report directories are exclusively created. Imported evidence files remain unchanged. The workspace is designed for one trusted local owner and a regular local filesystem, not a hostile or shared database. Digest and historical replay detect inconsistent or altered retained records but cannot prove authenticity or detect a fully coherent malicious rewrite of all data and corresponding hashes; use independent trusted backups and retain external review receipts. Keep it private, retain backups, and do not treat the digest as a signature. The database is not encrypted. Input files are capped at 4 MiB, 128 vendor IDs, 4,096 packet revisions, 4,096 decisions and historical snapshots, 64 criteria. Duplicate fields, unknown criteria, case-colliding IDs, invalid dates and invalid score types are rejected. CLI exit 0 success, 2 malformed, stale, held or failed state. An evaluated report can contain held vendors while still exiting 0.

## Verify

Run `python -B -m unittest test_workbench -v`. The 23 tests execute the actual CLI through complete intake, preview/review, report preservation, stale and duplicate controls, mandatory gaps and exception handling, forged decision identities, boolean revisions, invalid packet digests, row/body disagreement, old packet rehashing, corrupted historical review and a forged/rehashed review with updated decision bindings. The unchanged upstream components retain their own test suites. Exact original upstream packages and source files are included; their documentation and tests remain separately runnable under `upstream/`. Verify root SHA256SUMS and use `python -B package_release.py rebuilt.zip` to reproduce the archive. Original source provenance and rights are in PROVENANCE.md; no network is required.

