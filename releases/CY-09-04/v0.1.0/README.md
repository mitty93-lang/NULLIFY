# OriginPin v0.1.0

Check whether a Python dependency resolved from the registry and exact
artifact your team approved. OriginPin compares local resolution exports
without installing packages, resolving dependencies, or contacting a
registry.

**Catalogue:** CY-09-04 — Dependency and package registry security  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python origin_pin.py example.json --fail-on-drift

The example shows an unexpected registry label and exits 1 with the
optional gate. Valid reports otherwise exit 0; invalid input exits 2.
Use - as filename to read stdin.

## Inputs and decisions

Supply pins and resolved arrays. Each row has project, version,
registry (opaque identifier, not a URL), and sha256 (hex digest).
One row per normalized project is allowed in each array. Normalize
and compare separate platform exports separately. Project names follow
the [Python packaging normalization rules](https://packaging.python.org/en/latest/specifications/name-normalization/).
Version and registry labels match exactly. Digest casing is ignored.
OriginPin flags missing or unpinned projects and changed versions,
registry labels or digests. It checks declared evidence, not repository
authenticity or what package files actually contain.

Use it at a dependency approval or CI handoff. Limits: 16 MB and
100,000 rows per array. Public code makes name matching reproducible.
Run `python tests.py`, verify SHA256SUMS, and see LICENSE and NOTICE.
