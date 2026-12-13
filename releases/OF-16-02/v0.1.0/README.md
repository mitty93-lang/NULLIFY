# NULLIFY AttestPrep Evidence Register v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue offering OF-16-02, SOC 2 readiness assessment.

## About

AttestPrep helps compliance and customer-trust teams check whether an internal evidence register covers the date windows in their readiness plan. It reports missing days and prepares an owner-sorted remediation queue, without reading the underlying evidence or contacting other systems. Use it to prepare an evidence collection sprint, find stale decisions, or hand over open items before an independent examination. The published source lets teams reproduce the checks and keep evidence registers local.

## Quick start

Extract the ZIP and use Python 3.10 or newer:

```sh
python attestprep.py --stdin --as-of 2026-12-13 < example-input.json
python attestprep.py --stdin --as-of 2026-12-13 --format csv < example-input.json > remediation.csv
python -m unittest -v
```

The example has three requirements. One is covered, two have evidence gaps, and one gap is overdue. The overdue recovery item lacks eligible evidence for the full month: the first review is stale and the second is still pending.

## Input and operation

In stdin mode supply one JSON object with `plan` and `evidence_register`. In file mode supply those two underlying JSON objects in matching positional paths. The included example gives all fields. A plan requirement defines a unique control and evidence-kind pair, an owner, the inclusive coverage dates, a due date and the maximum accepted review age. Activities have unique reference IDs, documented coverage dates, review status and a declared lowercase SHA-256 reference. Dates are YYYY-MM-DD. Accepted or rejected evidence must have a review date at or after its interval ends and at or before the cutoff. Pending means no review date.

Eligible intervals are clipped to the requirement window and merged; overlap never inflates covered days. The age comparison includes its threshold date. A gap is overdue only after its due date. Rows outside the plan are counted; the tool does not mistake them for evidence of coverage. JSON lists per-requirement missing dates, accepted references, exclusion counts, ownership and input digests. CSV shows only evidence gaps, ordered by due date, owner and control.

Exit 0 means output was written. Exit 2 means input rejected. With `--require-complete`, exit 3 means output was written and at least one requirement lacks evidence. Limits: 24 MiB per input and 40,000 rows per array. Only a caller-supplied plan is applied. The package does not determine SOC 2 conformity, certify controls, authenticate evidence metadata, or inspect underlying evidence documents.

Background: [AICPA SOC 2 Description Criteria](https://www.aicpa-cima.com/resources/download/get-description-criteria-for-your-organizations-soc-2-r-report). No proprietary criteria or client evidence is distributed. Source and fictional examples use the repository attribution terms in LICENSE.
