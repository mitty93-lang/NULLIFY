# SampleVerdict v0.1.0

## About
Reconcile evidence-review outcomes against the exact frozen audit draw that selected them. Audit teams can find missing reviews, sample shortfalls, owner self-review and findings from an evidence review without opening files. Public source documents the traceability rules.

## Quick start
Unzip and run `python sampleverdict.py example.json` with Python 3.9+. The sample reports one missing access review and an empty backup stratum with a one-item shortfall. `python tests.py` checks the package.

## Connect FramePick
Supply as_of, sample (the complete FramePick CY-16-08 JSON output), owners (stratum to owner ID) and reviews. Run first with reviews empty to compute sample_sha256. Each review has stratum, id, reviewer, reviewed date, sample_sha256, evidence_sha256 and decision (pass, finding or unable). Preserve the evidence file separately. This tool checks digest syntax and selection identity, not the underlying evidence contents. A stratum is ready only when its full requested sample passed independent recorded reviews, not merely because all available items were reviewed.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
