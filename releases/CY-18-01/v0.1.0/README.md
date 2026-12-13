# ModelRoster v0.1.0

Find AI model deployments that do not match the version your team approved.
ModelRoster compares an approved model registry with a deployment export,
showing unknown records, artifact digest differences, retired versions,
unapproved environments, and missing owners.

**Catalogue:** CY-18-01 — AI asset and model inventory  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python model_roster.py example.json --fail-on-issues

The example shows one matching deployment and one hash mismatch. It exits
1 with the flag; without the flag, a valid report exits 0. Invalid input
exits 2. Use - as the filename to read stdin.

## Input and results

Supply registry and deployments arrays in one JSON object. Each registry
row requires model, version, sha256, owner (an identifier or null),
state (approved or retired) and allowed_environments (an array of names).
Each deployment row has deployment, model, version, sha256 and
environment. SHA-256 digests must contain 64 hexadecimal characters.
Model names, versions and environment labels match exactly. Normalize
names and obtain actual file digests in your export process before using
the tool: it compares supplied digests and does not open artifacts.

A deployment may show multiple issues. The report also lists approved
models without a verified match in that snapshot, which can distinguish
a planned release from a mismatch. Limits: 32 MB, 100,000 rows per array
and 200 allowed environments per registry row.

Use it for rollout handoffs, ownership audits, and retirement checks.
Publishing the code lets platform owners reproduce the inventory decisions
without accessing a hosted service. Test with `python tests.py`, verify
SHA256SUMS and see LICENSE and NOTICE.
