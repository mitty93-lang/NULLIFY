# CountCloak v0.1.0

Share categorical counts without publishing rows for individual people
or counts from sparse groups. CountCloak runs locally and produces
thresholded summaries with complementary suppression.

**Catalogue:** CY-11-11 — Privacy-enhancing computation  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python count_cloak.py example.json

The example releases one category with count 3. It hides a rare category
and an additional category, and reports that suppression was applied.
Use - as filename for stdin. Valid JSON reports exit 0; invalid input exits 2.

## Input and disclosure rules

Provide k (integer 2–1,000) and records. Each record has subject, cohort,
and category identifiers; use pseudonymous subjects and non-identifying
labels. A subject can have one category per cohort. Identical rows count
once and conflicting classifications reject input.

Cells below k are hidden. If exactly one cell is below k and another cell
exists, the smallest remaining cell is also hidden, with ties resolved by
label. Cohorts with no remaining publishable cells are omitted. Output
omits all subject IDs, suppressed category labels, totals, and raw rows.
Limits: 16 MB and 200,000 input rows.

Use one report at a time for low-risk internal summaries. Thresholding is
not differential privacy and repeated or overlapping reports can disclose
more when compared with each other or with known totals. Review combined
outputs and cohort/category names before sharing. Public code makes the
disclosure rules auditable. Run `python tests.py`, verify SHA256SUMS and
see LICENSE and NOTICE.
