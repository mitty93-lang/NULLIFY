# RunnerLane v0.1.0

## About
Reconcile a saved CI job inventory with the runners available to it. Platform teams can see when untrusted validation could land on a persistent or secret-enabled runner, even when a suitable runner is also eligible. The package checks declared policy offline and includes reproducible public tests.

## Quick start
Unzip and run `python runnerlane.py example.json` with Python 3.9+. The example shows one mixed-routing concern, one ready release job, and one unmatched job. Run `python tests.py` to verify.

## Input and output
The JSON has runners with id, labels, isolated, ephemeral, enabled and secrets_allowed. Jobs have id, labels, trigger (trusted/untrusted) and needs_secrets. Capture only runners already eligible for the repository and service group being reviewed. A candidate must match every job label. For untrusted jobs, a candidate needs isolated and ephemeral execution and no secret access; one qualifying candidate does not neutralize an incompatible one. A trusted job requesting secrets needs a runner that allows them. Review the reported candidates and counts before changing your runner configuration. The tool neither executes a workflow nor probes any runner.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
