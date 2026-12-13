# InferenceWindow v0.1.0

Find which model versions missed their latency or error targets in an
exported time window. InferenceWindow uses local request metadata and
rejects inputs containing prompts or model responses.

**Catalogue:** CY-18-07 — Model runtime monitoring and incident response  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python inference_window.py example.json --fail-on-issues

The example reports a p95 latency overage and exits 1 with the gate.
Invalid input exits 2; a valid report without the gate exits 0.
Use - as filename to read stdin.

## Input and output

Supply policies, requests and window_minutes. Policies have model
(include version in this identifier), min_samples, max_p95_ms and
max_error_basis_points, where 100 basis points is 1%. Requests have id,
model, when (UTC YYYY-MM-DDTHH:MM:SSZ), latency_ms and outcome (ok, error,
or timeout). IDs must be unique per model. Include only opaque identifiers.
Window sizes are 1–1,440 minutes, anchored at the Unix epoch.

Windows with insufficient samples are reported separately and do not
claim a budget overage. p95 uses nearest rank by sorting observed request
latencies. Errors and timeouts both count toward the error budget;
comparisons use exact integer ratios before rounding rates for display.
Models with no matching requests are listed. This cannot establish
uptime where telemetry is absent and does not connect to endpoints.
Limits: 24 MB and 200,000 entries per array.

Use it to compare a deployment's results to the agreed service target or
prepare an incident handoff. Public code makes the calculations auditable.
Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
