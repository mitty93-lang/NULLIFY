# SettlementWatch v0.1.0

Find payment records that deserve a closer review, such as repeated
capture references, capture totals above authorization, and refunds
above capture. SettlementWatch works on a redacted local export and
makes no payments, refunds, connections or account changes.

**Catalogue:** CY-05-04 — Payment and transaction fraud detection  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python settlement_watch.py example.json --fail-on-review

The example shows a capture exceeding the supplied authorization. Exit
1 is the optional review gate; exit 2 is invalid input. Other reports
exit 0. Use - as filename for stdin.

## Inputs and decisions

Provide an events array. Each row has event, payment, reference,
operation (authorize, capture or refund), currency (three uppercase
letters), and minor (positive integer minor-unit amount). Use opaque
identifiers only, never card data or account numbers. Export a complete
record set per payment. Normalize authorizations to additive amounts;
do not supply intermediate replacement authorizations or reversals.

Distinct event IDs with one operation reference prompt review and are
counted once if amounts agree. Identical event-ID repeats are counted
separately as replays. Conflicting event IDs reject input; conflicting
operation references or mixed currency omit totals instead of guessing.
Findings are records to review, not proof of fraud. Limits: 24 MB,
200,000 rows and one trillion minor units per event.

Public code makes reconciliation auditable. Run `python tests.py`,
verify SHA256SUMS, and see LICENSE and NOTICE.
