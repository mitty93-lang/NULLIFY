# FieldCurtain v0.1.0

## About
Remove named fields from JSON before sharing it with a model. Data stewards can prepare records for summaries without including selected identifiers. Public source and tests document exact field handling.

## Quick start
With Python 3.9+, run `python fieldcurtain.py example.json --require-match`. The result removes two fields while retaining the sample's public value. Run `python tests.py` to check the package.

## Input and output
Provide a record object and rules array in UTF-8 JSON. Use dot-separated exact keys; an intermediate * expands arrays only. Longer paths run first. Output contains the cleaned record and removal counts. Required rules with no match produce exit 2 and no report. Check undeclared fields before sharing: this tool does not inspect free text. Limits are 8 MiB and 200 rules.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
