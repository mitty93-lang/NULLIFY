# VendorGrade v0.1.0

Build a vendor security scorecard from evidence your own team reviewed.
VendorGrade calculates a weighted assessment and separately reports how
much fresh evidence it used. It makes no vendor or Internet requests.

**Catalogue:** CY-16-05 — Vendor security ratings  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python vendor_grade.py example.json --as-of 2026-12-13 --fail-on-required-gaps

The example has 25% evidence coverage and a missing required criterion.
The gate exits 1 for required gaps, invalid input exits 2, and valid
input otherwise exits 0. Use - as filename to read stdin.

## Inputs and interpretation

Supply criteria, vendors and evidence arrays. Criteria have id, weight
(integer 1–1,000), max_age_days (0–3,650), and required (boolean). Vendor
rows have id and owner. Evidence has vendor, criterion, observed
(YYYY-MM-DD), and score (integer 0–100). Export a single observation
per criterion and vendor. Evidence beyond its age allowance is stale.
The overall score is a weighted mean of fresh evidence only; incomplete
scores are marked partial. A missing score is not zero. Coverage is
fresh criterion weight divided by total weight. Do not compare partial
scores with different coverage as equivalent.

Use it for internal procurement reviews. Output expresses your
operator-supplied rubric, not a third-party rating or verified fact.
Limits: 16 MB, 1,000 criteria, 10,000 vendors, 100,000 observations and
200,000 criterion/vendor evaluations. Public code keeps the formulas
auditable. Run `python tests.py`, verify SHA256SUMS, see LICENSE and NOTICE.
