# LossPacket v0.1.0

## About
Reconcile incident expense lines with their invoice records before reviewing a cyber claim. Recovery leads can identify unallocated expenses, reject over-allocation, and retain invoice evidence IDs to answer requests. Public source and tests make the arithmetic reproducible.

## Quick start
Unzip and run `python losspacket.py example.json` with Python 3.9+. The example allocates 5,000 USD minor units across two categories and 1,500 EUR minor units to recovery. Run `python tests.py` to verify.

## Input and output
Provide invoices with id, currency, amount_minor and opaque evidence reference. Provide allocations with id, invoice, category and amount_minor. Amounts are positive integer minor units in the invoice currency; use the correct minor-unit scale when preparing exports. The ledger never adds different currencies together. It does not open invoice files, check coverage, or file a claim. Errors exit 2 and produce no ledger.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
