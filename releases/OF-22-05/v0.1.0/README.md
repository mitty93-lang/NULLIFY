# LossEvidence v0.1.0

Reconcile expense lines with saved receipt references before sending a claim packet for human review. The report separates supported totals from missing, over- and under-documented totals, and prevents reused receipts from contributing more than once. It does not decide insurance coverage, verify receipt authenticity, or submit a claim.

Run `python loss_evidence.py example.json` with Python 3.10+. The demonstration fixture is artificial. For actual review bring approved local metadata only: a three-letter `currency`, `lines` with unique line IDs, category and `minor` amount, and `receipts` with line, receipt and minor. All amounts are nonnegative integers in the same currency's minor unit; no conversion or allocation. Give multiple supporting receipts unique IDs. Reuse of an ID disqualifies every line using it. Zero-valued lines require independent supporting records like any other line.

Exit 0 fully matched, 1 review needed, 2 invalid input. Supported totals include only lines whose documentation fully matches. Preserve original receipts separately and do not publish real packet metadata.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
