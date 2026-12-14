# BoundaryExport v0.1.0

## About
Build a small structured preview for review before information crosses two declared boundaries. Data stewards can export only named scalar fields, reject unsafe shapes, and keep a digest of the policy and resulting preview. Public fixtures show exactly what is omitted.

## Quick start
Unzip and run `python boundaryexport.py example.json` with Python 3.9+. The sample retains only status and one optional count and omits source record IDs. Run `python tests.py`.

## Prepare the policy
Supply policy with id, source_boundary, target_boundary and fields, then records with id and values. Field rules have an exact path (up to eight object keys), unique output name, type (id, enum, count or boolean), required and choices (nonempty only for enum). No arrays, regex, free text or wildcard fields are emitted. Unknown keys are dropped. Missing required and invalid selected values reject the entire preview. Treat an id as an opaque token; use enum instead when only known values should cross. SHA-256 receipts hash canonical JSON objects, not the printed file bytes. This tool builds a local preview; it does not approve it, cross a network boundary or replace a deployed cross-domain guard.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
