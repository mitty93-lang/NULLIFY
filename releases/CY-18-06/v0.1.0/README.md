# GuardMetrics v0.1.0

## About
Check whether an AI safeguard's offline qualification counts support predeclared performance requirements. Reviewers can separate a passing point estimate from sufficiently precise evidence, without reading prompts, cases or model outputs. The tool evaluates submitted aggregate counts; it does not run a model, produce adversarial examples or alter safeguards.

## Quick start
Unzip and run `python guardmetrics.py example.json` with Python 3.9+. The sample has one cohort meeting both bounds, one too small and one whose intervals do not meet the specified limits. Exit 1 denotes review, so it is the expected sample exit. Run `python tests.py`.

## Prepare a report
Supply model_sha256, criteria, and cohorts. Criteria have confidence_percent, minimum_n and two limits in parts per million (minimum_flagged_positive_ppm and maximum_flagged_negative_ppm). Each cohort contains its opaque label, flagged_positive/total_positive and flagged_negative/total_negative counts. Positives are authorized inert examples that should be flagged; negatives are examples that should not. Predeclare cohort definitions and thresholds before evaluation. The lower positive and upper negative Wilson limits are compared to the thresholds, using unrounded values. Independent observations are assumed. Correlated or duplicated trials require a different analysis; intervals are per metric and cohort, not adjusted for multiple comparisons. [NIST Wilson interval reference](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
