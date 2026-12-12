# NULLIFY Compliance Evidence Freshness Review v0.1.0
Catalogue: OF-16-08, Compliance evidence operations. Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Automated development assistance: Clueweld (ChatGPT).

Offline Python 3.10+ CLI. It matches evidence records to the control list, selects the newest observation for each control, and flags missing, stale and soon-due evidence. It uses the maximum age you declare for each control; it neither reads evidence files nor judges their contents.

    python evidence_review.py example.json --as-of 2026-12-12
    python -m unittest -v
    python package.py

Use a local JSON object with a "controls" array ({id,max_age_days}) and an "evidence" array ({id,control_id,observed_on}). IDs are case-sensitive. Dates use YYYY-MM-DD. Age and --due-soon-days must be integers from 0 to 3650. Evidence stays current through observed_on + max_age_days, inclusive. A control without evidence is missing. The CLI rejects duplicate IDs and JSON keys, future dates and unknown control references; ties on date use the lexicographically last evidence ID. Output is JSON; launch-time attribution and errors go to stderr. Invalid input exits 2.

This tool is a renewal-planning aid, not an auditor, risk determination or certification. Input metadata can be sensitive; it stays local. The vocabulary is informed by the [NIST OSCAL Assessment Results Model](https://pages.nist.gov/OSCAL/documentation/schema/assessment-results-layer/assessment-results/); this tool uses its own simpler schema.

License: LicenseRef-NULLIFY-Attribution-1.0. See LICENSE and NOTICE.
