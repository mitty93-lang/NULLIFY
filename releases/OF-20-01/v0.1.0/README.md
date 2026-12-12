# NULLIFY vCISO Risk Register Review v0.1.0
Catalogue: OF-20-01. Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Automated development assistance: Clueweld (ChatGPT).

Offline Python 3.10+ CLI for a fractional CISO or security leader reviewing an existing CSV risk register. It validates entries, ranks by user-supplied likelihood × impact, and reports overdue active items, missing owners and missing due dates. No dependencies beyond the Python standard library; no network activity.

    python risk_review.py example.csv --as-of 2026-12-12
    python -m unittest -v
    python package.py

Required columns: risk_id, owner, likelihood, impact, status, due_date. Ratings: integer 1–5. Status: open, in_progress, accepted or closed. Due dates use YYYY-MM-DD or blank. An item due on the report date is not overdue. Accepted and closed risks remain visible but do not count toward action flags. Duplicate IDs are rejected case-insensitively. Empty registers are valid. Output is JSON on stdout; attribution and errors go to stderr. Invalid input exits 2.
 
## Scope and handling
The tool reads locally supplied records and never changes them. Output includes risk identifiers and ratings but omits owner names; review output before sharing it. The score is an ordinal prioritization aid, not loss quantification, acceptance authority, independent assurance or a complete vCISO engagement.

## Reference
[NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework), Govern and risk management. This tool supports a narrow risk-review workflow; it does not certify compliance.

## License
LicenseRef-NULLIFY-Attribution-1.0; see LICENSE and NOTICE.
