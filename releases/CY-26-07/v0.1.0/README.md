# BenchmarkFence v0.1.0

## About
Audit the split manifest for a defensive security benchmark before publishing scores. Dataset maintainers can detect exact content reuse, shared event-family groups, source overlap into a test holdout, or inadequate test label coverage without opening any sample. Public code makes the integrity checks reproducible.

## Quick start
Unzip and run `python benchmarkfence.py example.json` with Python 3.9+. The sample passes declared checks and reports two held-out test records. Run `python tests.py` for duplicate, overlap, label shortfall and 5,000-record scaling evidence.

## Prepare the manifest
Supply min_test_per_label, require_holdout_sources, and records with id, group, label, split (train/validation/test), source and sha256. Compute hashes and group relations independently before exporting. Group IDs should cover related variants, not just exact bytes. The tool reports aggregate overlap counts and a canonical manifest identity without outputting record IDs, source IDs or content digests. It does not test for near-duplicate samples beyond supplied group IDs, validate claimed source identity, train models or process any sample content. Exit 0 passes the declared checks, 1 indicates blockers, and 2 indicates invalid input.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
