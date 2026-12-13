# BoardPulse v0.1.0

Turn security metrics into a two-period scorecard that shows what improved,
what missed target, and what was never measured. BoardPulse uses local
counts supplied by the reporting team and does not contact data sources.

**Catalogue:** CY-16-09 — Executive and board cyber reporting  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python board_pulse.py example.json

The example shows a rate rising from 80% to 90% while missing the 95%
target. A valid report exits 0. With --fail-on-gaps, a missed target,
missing period or zero denominator exits 1. Invalid input exits 2.
Use - as filename to read stdin.

## Input and output

Supply current and previous period labels, plus definitions and
measurements arrays. A definition has id, owner, direction (at_least or
at_most), and target_basis_points (integer 0–10,000; 9,500 is 95%).
A measurement has id, period, numerator and denominator. Counts must
be nonnegative integers with numerator no larger than denominator.
Submit one measurement per metric and period; an empty cohort uses 0/0
and is reported separately from a missing observation.

The report presents raw numerator/denominator pairs alongside rates,
absolute change and target status. Comparisons use exact ratios before
rounding for display. Keep metric populations and definitions stable
between periods; trends between unlike groups are not comparable.
Limits: 12 MB, 10,000 definitions and 20,000 measurements.

Use it for recurring executive and board reporting. Public code lets
reviewers reproduce calculations and identify missing data. Run
`python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
