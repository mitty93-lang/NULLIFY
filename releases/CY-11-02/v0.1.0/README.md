# DataShelter v0.1.0

## About
Find datasets whose sensitivity evidence and cloud account posture both warrant review. Data stewards can join aggregate CSV classification output to provider-account inventory checks without exposing column names or values. Public source and tests make the prioritization inspectable.

## Quick start
Unzip and run `python datashelter.py example.json` with Python 3.9+. The sample flags one cloud location with a sensitivity signal and disabled logging, and another without a current scan. Run `python tests.py` to check the package.

## Prepare the inputs
Supply as_of and max_age_days, locations with dataset, provider, account and snapshot IDs, cloud as saved CloudRoster CY-10-14 output, and scans with dataset, snapshot, scanned date and a saved ColumnSignal CY-11-01 report. Use opaque IDs and assign one snapshot identifier per source export. The tool validates counts and exact provider/account and snapshot matches. Missing evidence is not a clean result. Shape matches are a review signal, not classification proof. No raw data, headers or column counts are included in the output; location issues and match presence are retained.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
