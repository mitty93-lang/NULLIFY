# EvidencePort v0.1.0

## About
Translate saved output from three NULLIFY tools into one small defensive evidence interchange format. Operators can copy aggregate monitoring, backup posture and training counts into a dashboard or evidence workbook without carrying across feed names, cloud account IDs or learner records. Public fixtures document transformations.

## Quick start
Unzip and run `python evidenceport.py example.json` with Python 3.9+. The fixture yields three summaries. Run `python evidenceport.py example.json --format csv > summary.csv` for a long-format metrics sheet. Run `python tests.py` for the CLI and validation tests.

## Prepare the input
Supply reports as an array of report_key, source and report, with source set to feedgrid (CY-19-04), volumecover (CY-10-01), or trainingreceipt (CY-06-07). Use an opaque report_key rather than sensitive names. The adapter reconciles reported counts against cloned row evidence and rejects unsupported or conflicting records. SHA-256 receipts hash deterministic JSON encoding of the supplied report, not the original file bytes. Metrics count within each report; the adapter does not combine cohorts across sources or infer complete coverage. It has no runtime connectors, plugins or network access.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
