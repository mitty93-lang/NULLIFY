# BuilderWitness v0.1.0

Check that exported build provenance names the builder, source revision,
output digests and input materials your release policy expects.
BuilderWitness reads local JSON and produces a deterministic gate report.
It does not contact a build service or run an artifact.

**Catalogue:** CY-09-02 — Build provenance and attestations  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python builder_witness.py example.json

The example reports a missing required source material and exits 1. Use
--report-only for exit 0 on valid reports, or use - as filename for
stdin. An invalid export exits 2.

## Input and meaning

Supply policy and records. Policy has builder, source, revision, subjects,
materials and allow_extra_materials (boolean). Subjects and materials are
arrays of id and SHA-256 hex pairs. Each record has id, builder, source,
revision, subject, sha256, and materials. IDs are case sensitive and
hash case is ignored. Normalize signed provenance into this schema
after separately authenticating it against your trust policy.

A matching record must satisfy all policy fields. More than one exported
record can cover a subject, but any mismatching record still triggers
the default gate. Extra materials are always listed and only allowed
when the flag is true. Limits: 16 MB, 10,000 records and 500 material
or subject entries per list.

Use it for release handoffs and evidence clearly separated from source
authenticity or signature verification. Public code makes the policy
checks auditable. Run `python tests.py`, verify SHA256SUMS and see
LICENSE and NOTICE.
