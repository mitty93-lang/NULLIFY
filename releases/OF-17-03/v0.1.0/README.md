# PlantTriage v0.1.0

## About
Turn saved industrial timing summaries into a local triage handoff for plant monitoring teams. It checks recorded exports for consistency, assigns each declared series to an owner and distinguishes collector gaps from error responses and high latency. Public source and fixtures make the review rules reproducible.

## Quick start
Unzip and run `python planttriage.py example.json` with Python 3.9+. The sample reports one collector issue, one error response and one p95 budget breach. Run `python tests.py`.

## Connect the evidence
Supply ledger, an unmodified SequenceLedger CY-17-04 JSON result, and routes with segment, protocol, owner, min_valid_pairs and p95_budget_ms. Use opaque labels and the team's own latency budgets. The tool recalculates sample counts and nearest-rank p50/p95; thresholds are not used when too few valid pairs exist. Error responses and missing or inconsistent observations remain separate. The report contains only grouped metadata and recorded owners. It never scans or connects to industrial equipment or sends escalation messages.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
