# RenewalDesk v0.1.0

RenewalDesk gives risk and finance teams one calendar for the paperwork and internal reviews they must complete before commercial cyber policy renewal. It calculates deadlines from dates and lead times their team has already approved, then separates upcoming, overdue and completed work.

Run `python renewal_desk.py example.json` with Python 3.10+. The fictional record demonstrates one overdue task and one due within seven calendar days. `python tests.py` runs the extracted package checks. No dependencies or services.

Use opaque IDs and calendar dates (YYYY-MM-DD). Enter `lead_days` as calendar days before expiration, including zero for the expiration date. Completion needs an internal evidence ID; dates after the review snapshot are rejected. Dates are not shifted for holidays, weekends or time zones. The exact source is identified by SHA-256. Keep underlying policy documents and recipients outside this export. Exit 0: no overdue open tasks; 1: overdue open tasks, report emitted; 2: invalid input.

This is an administrative paperwork tracker. It does not interpret terms, compare carriers, make a coverage determination, give insurance advice, or send documents.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
