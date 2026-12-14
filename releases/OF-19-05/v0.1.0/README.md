# TenantBrief v0.1.0

TenantBrief turns one approved monthly count export into a report for a single customer or a consolidated operations report. Security providers can give reviewers the appropriate view without attaching the underlying multi-customer spreadsheet. No service, ticketing system or endpoint is contacted.

## Use the bundled example
Run `python tenant_brief.py example.json --tenant North` for one tenant. Run `python tenant_brief.py example.json --fleet` for consolidated counts. Python 3.10+; no dependencies. Run `python tests.py` for the extracted-package checks.

## Prepare a real export
Provide one row per tenant in the selected calendar month; use opaque tenant IDs and label open/new/closed/escalated/overdue exactly as shown. Open and overdue are end-of-month counts; new/closed/escalated are supplied monthly counts. The file contains no case titles, secrets, device IDs, or account records. The report does not infer ownership, validate ticket systems, or authenticate the operator. Keep the source export private and hand reports only to approved recipients.

An explicit tenant selection returns one matching row and a priority marker based on overdue or escalated counts. The fleet report emits no tenant IDs and suppresses counts below five tenants by default. `--min-tenants` can raise the threshold (supported minimum three). Suppression reduces small cohort disclosure; it is not anonymity and must not be relied on across overlapping exports. Exit 0 valid, 1 suppressed, 2 invalid or unknown tenant; no report on invalid inputs.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
