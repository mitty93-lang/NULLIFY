# TraceJoin v0.1.0

Put cloud, SaaS and identity audit exports into chronological evidence
timelines. TraceJoin joins supplied tenant and trace IDs, accounts for
duplicate events and highlights source sequences inconsistent with time.
It reads local files only and makes no account or endpoint connection.

**Catalogue:** CY-15-04 — Cloud, SaaS and identity forensics  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python trace_join.py example.jsonl

The example reports one source sequence reversal. With --fail-on-sequence,
a reversal exits 1; other valid reports exit 0. Malformed export exits 2.
Use - as filename to read stdin.

## Input and findings

Use JSON Lines with tenant, trace, source, id, action, actor, when,
sequence. Keep identifiers opaque. Times are UTC YYYY-MM-DDTHH:MM:SSZ.
Sequence is a nonnegative integer within a source or null if unavailable.
Normalize all producers prior to input. Record identity is tenant,
source and id; exact repeats count once and conflicting copies reject
the input. Trace identities never cross tenants.

Within a trace, a source row flags when its sequence is no greater
than a sequence at an earlier second. Rows sharing a second have no
asserted chronological ordering. Run the comparison only when the
source's sequence is intended to increase; resets and clock changes
can explain findings. It does not validate evidence authenticity.
Limits: 48 MiB, 8,192 bytes per line and up to 300,000 lines.

Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
Public code makes joins and sorting reproducible.
