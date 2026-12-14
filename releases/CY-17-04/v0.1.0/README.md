# SequenceLedger v0.1.0

## About
Reconstruct round-trip timing and show missing or inconsistent observations from saved industrial monitoring metadata. Plant monitoring teams can separate a missing request or response from a slow matched exchange and retain a readable latency summary. The package never opens captures, decodes packets, sends protocol messages or contacts equipment.

## Quick start
Unzip and run `python sequenceledger.py example.json` with Python 3.9+. The sample shows one paired exchange at a 100 ms budget, one 250 ms pair outside budget, and two unmatched observations. Run `python tests.py`.

## Prepare metadata
Supply max_roundtrip_ms and events. Use opaque segment, protocol label, collector session and exchange IDs, phase (request/response), observed time (UTC with milliseconds), and result (null for request; ok/error/unknown for response). Matching requires all four IDs. Keep separate collector sessions distinct so reused exchange IDs do not collide. Latency percentiles use nearest rank on pairs with nonnegative recorded duration and include budget violations. Missing data and inconsistent times are not automatically packet loss. The CLI reads only the supplied JSON and rejects payload or addressing fields.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
