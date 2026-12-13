# QueryBudget v0.1.0

See which database accounts exceeded expected activity or touched a
resource without a defined budget. QueryBudget aggregates supplied audit
metadata by UTC day, actor, resource and operation. It does not ingest SQL
or access a database.

**Catalogue:** CY-11-04 — Database activity monitoring and access control  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python query_budget.py example.json --fail-on-issues

The example reports one action and one row-budget overage. The optional
gate exits 1 when any finding exists, while invalid input exits 2. Other
valid reports exit 0. Use - as filename to read stdin.

## Input and decisions

Supply budgets and events arrays. A budget has actor, resource,
operation (read, write or ddl), max_actions and max_rows. Events have
id, when (UTC YYYY-MM-DDTHH:MM:SSZ), actor, resource, operation, outcome
(allowed or denied), and rows (integer 0–1 billion). Denied operations
must report zero rows; they appear separately and do not consume
allowed-action budgets. Maximums are inclusive. IDs match exactly and
duplicates reject the input, rather than double-counting activity.

Export approved opaque identifiers and keep audit sources authoritative.
The report does not enforce database permissions or query behavior.
Limits: 24 MB, 100,000 entries in each array. Use it for access-review
handoffs and to check expected bulk activity across systems. Public
code makes the calculations reproducible. Run `python tests.py`, verify
SHA256SUMS and see LICENSE and NOTICE.
