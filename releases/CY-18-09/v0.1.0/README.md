# DatasetGate v0.1.0

Check training data manifests before training or publishing a dataset.
DatasetGate finds content or source groups that appear in more than one
split, repeated row IDs and records outside the approved source scope.
It reads local metadata only and does not publish or copy source data.

**Catalogue:** CY-18-09 — Training data integrity and privacy  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python dataset_gate.py example.jsonl --allow-source curator

The example contains a repeated content fingerprint across train and test
and therefore exits 1. Add --report-only to return 0 for valid reports
regardless of findings. Malformed input exits 2. Use - to read stdin.
Repeat --allow-source for additional authorized sources.

## Inputs and interpretation

Use JSON Lines with id, source, split, group, content_sha256 and approved.
Split is train, validation, or test. Use opaque group IDs for records that
must stay together, or null if no grouping applies. Digests must be
64 hex characters from a consistently normalized payload in your approved
preparation workflow. The approved field is boolean. The program does
not read underlying data or validate the claims in its manifest.

The output gives split counts and aggregated findings only. Unique
fingerprints or groups crossing splits each count once. Running it on
an empty input is not a passing check. It detects exact duplicates only,
not near copies or disclosure inside approved content. Limits: 48 MiB,
8,192 bytes per line, 300,000 lines and up to 100 allowed sources.

Use it as a transparent gate before training or exporting evaluation data.
Public code makes the counting rules reproducible. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
