# EventBuckets v0.1.0

Turn a local export of security events into counts by time, source, and
outcome. EventBuckets consolidates identical repeated events without
sending data to a hosted service or connecting to a data store.

**Catalogue:** CY-12-04 — Security data lakes and analytics  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python event_buckets.py example.jsonl --minutes 30

The example reports two 30-minute buckets and one duplicate. Output is
JSON. Use - as filename to read stdin. Exit 2 indicates invalid input
or limits exceeded; a valid report exits 0.

## Inputs and results

Supply one JSON object per line with id, source, outcome and when. Times
are UTC YYYY-MM-DDTHH:MM:SSZ, from 1970 onwards. Normalize producer
labels upstream. Bucket width is 1–1,440 minutes, anchored at the UTC
Unix epoch. A timestamp at a boundary belongs to the new bucket.
Matching source and ID are deduplicated only when timestamp and outcome
also match; contradictory records reject the export. Blank lines are
ignored. Output contains aggregate counts and no record IDs. Limits:
500,000 lines, 8,192 bytes per line and 64 MiB input.

Use it to check daily event volumes, validate normalized exports, or
handoff aggregate results to another analytics tool. Public code lets
teams verify the grouping and repeat the same calculation. Run
`python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
