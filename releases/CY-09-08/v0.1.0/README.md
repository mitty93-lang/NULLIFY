# AdmissionStamp v0.1.0

Decide whether one release digest has all the current evidence required
for a particular environment. AdmissionStamp checks local records and
returns an admission decision. It never deploys software or accesses
a build or production system.

**Catalogue:** CY-09-08 — Release policy and admission gates  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python admission_stamp.py example.json --as-of 2026-12-13T22:45:00Z

The example has a pending check and exits 1. Run with pass.json for
an example that exits 0. Exit 2 means invalid input. Use - to read stdin.

## Inputs and decisions

Supply target, candidate (SHA-256 hex), requirements and evidence.
A requirement has check, attestor and max_age_minutes (0–525,600).
An evidence row has id, check, attestor, artifact (SHA-256 hex), target,
when (UTC YYYY-MM-DDTHH:MM:SSZ) and result (pass, fail or pending).
Matching uses exact target, digest and attestor. The latest qualifying
receipt wins. Contradictory latest results hold; stale, missing, failed
and pending also hold. Expiry is inclusive at the exact age boundary.

Authenticate the artifact and evidence source upstream. A supplied
attestor label does not prove identity. This gate checks a normalized
export and cannot attest to deployment. Limits: 16 MB, 1,000 requirements
and 100,000 receipt rows. Public source makes admission decisions auditable.
Run `python tests.py`, verify SHA256SUMS, and see LICENSE and NOTICE.
