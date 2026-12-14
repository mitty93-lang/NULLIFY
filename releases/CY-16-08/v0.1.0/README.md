# FramePick v0.1.0

## About
Select a reproducible evidence sample for independent conformity review using a fixed roster, a recording seed and an agreed sample count per category. Audit reviewers get exact identifiers, population counts and shortfalls without opening the underlying evidence. Public code and fixtures let a second reviewer reproduce the draw.

## Quick start
Unzip and run `python framepick.py example.json` with Python 3.9+. The example picks one of two access records, reports one missing change sample and one missing backup sample, and prints a digest of the roster. `python tests.py` reproduces the tested behavior.

## Input and output
Freeze the evidence roster and set sample counts before choosing an independently recorded seed. Supply UTF-8 JSON with seed, limits (category to count), and items (stratum, id). IDs contain only letters, numbers, dots, hyphens and underscores. Do not change the seed to pursue a preferred result. The roster digest commits to category membership and IDs, not to evidence contents. SHA-256 ranks the seed and each category/ID pair with unambiguous separators. The packages choose samples, not sample size or certification outcome. Up to 50,000 items, 1,000 strata and 8 MiB. Invalid input exits 2 with no report.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
