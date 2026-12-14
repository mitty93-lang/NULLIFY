# ModelConsent v0.1.0

## About
Keep AI release reviews attached to the exact weights, data receipt, evaluation and declared uses the reviewer saw. Release coordinators can detect stale approvals when an artifact changes, rather than reusing a previous decision. Public source makes manifest calculation and expiry rules reproducible.

## Quick start
Unzip and run `python modelconsent.py example.json` with Python 3.9+. The sample yields a manifest digest and three required reviews. `python tests.py` reproduces current, missing, expired and stale-review outcomes.

## Connect the workflow
Supply as_of, releases, reviews in UTF-8 JSON. Each release has model, version, lowercase hex weights_sha256, data_receipt_sha256, eval_sha256, and unique uses labels. Run once with an empty reviews array to get the manifest digest. Add reviews with model, version, role (data_rights, evaluation or release_owner), manifest_sha256, decision (approved or hold), and YYYY-MM-DD expires. A changed digest requires new reviews; expiry is inclusive of the recorded date. The tool checks review consistency, not reviewer identity, signatures or the underlying rights conclusion. It does not load models or contact services.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
