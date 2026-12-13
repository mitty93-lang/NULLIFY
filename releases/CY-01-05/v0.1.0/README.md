# SealTrail v0.1.0

Find assets with overdue seal inspections, mismatched recorded seals, or
inconsistent observations. SealTrail compares a local inspection export
with an expected asset register. It never contacts a sensor or device.

**Catalogue:** CY-01-05 — Physical tamper detection  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python seal_trail.py example.json --as-of 2026-12-13T23:15:00Z --fail-on-issues

The example shows a reported broken seal. The optional gate exits 1 on
a latest-state issue or unmatched observation; invalid input exits 2.
Other valid reports return 0. Use - as filename to read stdin.

## Inputs and decisions

Supply assets and observations arrays. Asset rows have asset, owner,
seal (an opaque identifier) and max_age_hours (integer 1–8,760).
Observation rows have id, asset, when (UTC YYYY-MM-DDTHH:MM:SSZ), seal
(opaque identifier or null) and condition (intact, broken, missing, or
unreadable). Intact observations must include a seal identifier; missing
or unreadable observations must leave it null. Use labels from an
authorized export and do not publish device or location details.

The latest recorded observation determines current findings. Multiple
conflicting records at the latest timestamp are preserved as an issue.
Historical concerning records are still counted so a later intact report
does not erase their existence; that count alone does not fail the gate.
An observation older than the recorded maximum age is stale. This is an
inspection handoff, not physical detection or proof of compromise.
Limits: 16 MB and 100,000 rows in either array.

Public source makes reconciliation auditable. Run `python tests.py`,
verify SHA256SUMS, and see LICENSE and NOTICE.
