# ColumnSignal v0.1.0

Find CSV columns that warrant a sensitivity review before a data handoff.
ColumnSignal counts recognizable email, network address, UUID and
international phone shapes without printing cells, headers, or hashes.
It reads only the file you name and contacts no services.

**Catalogue:** CY-11-01 — Sensitive-data discovery and classification  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python column_signal.py example.csv --fail-on-matches

The sample reports three matches and exits 1 with the optional gate.
Valid reports otherwise exit 0; malformed or oversized input exits 2.
Use - to read stdin.

## Input and interpretation

Accepts UTF-8 comma-separated text with a header by default.
Use --no-header for exports without one. Column numbers start at 1.
Every row must have the same width. Checks classify whole-cell shapes,
not arbitrary prose or hidden data. Phone matching uses a leading plus
and 8–15 digits. An address or UUID can be public or synthetic; a match
is a review signal, not proof of sensitivity. Limits: 12 MiB,
100,000 data rows and 500 columns. Small aggregate counts may still
be sensitive and should be shared only after review.

Public source makes counting inspectable. Run `python tests.py`,
verify SHA256SUMS, and see LICENSE and NOTICE.
