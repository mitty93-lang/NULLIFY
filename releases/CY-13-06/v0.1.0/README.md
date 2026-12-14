# HardeningDelta v0.1.0

## About
Compare two saved cloud-volume and DNS configuration baselines. Infrastructure teams can separate confirmed fixes from disappearing records, review newly observed systems, and see posture regressions. Public tests document the difference rules.

## Quick start
Unzip and run `python hardeningdelta.py example.json` with Python 3.9+. The sample clears an encryption issue, adds backup and DNS concerns, and distinguishes a missing volume record from a confirmed fix. Verify with `python tests.py`.

## Build two snapshots
Capture each day's VolumeCover CY-10-01 and ResolverRoster CY-03-09 JSON results using the same inventories and assessment policies. Place the two reports in baseline and current objects with captured, volume and resolver fields; use YYYY-MM-DD capture dates matching VolumeCover's as_of. Compare snapshots from different dates, oldest first. Output includes canonical observed-state digests and changed records. An unobserved record requires inventory reconciliation. Keep reports internal when they include resolver addresses. The tool never probes infrastructure or changes configuration. Invalid snapshots exit 2.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
