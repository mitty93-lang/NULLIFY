# NULLIFY Allowlist Rule Compiler v0.1.0

Build a staging allowlist from two local exports: reviewed approvals and observed application digests. A rule requires an exact match on scope, application, version, owner, and SHA-256 within an inclusive approval date range. The resulting JSON is a vendor-neutral handoff, not a host policy or an enforcement engine.

```sh
python allowlist_compile.py example-approvals.json example-inventory.json --as-of 2026-12-13
python -m unittest -q
```

Use the supplied schemas and opaque identifiers. The tool lists expired and future approvals, unmatched observations, conflicting observed digests, and approval IDs that have no matching observation. It accepts no wildcard rules. Distinct digests for the same scope, app, version and owner go to review, even when one was previously approved. Only exact SHA-256 syntax is accepted; the tool neither verifies that an export describes a real binary nor grants approvals. Review input provenance and test proposed rules before translating them into any enforcement platform.

Python 3.10+, standard library. Up to 4 MiB and 20,000 rows per file. Disallowed fields and malformed dates cause a nonzero exit without partial rule output. Catalogue: CY-02-08. Design reference: [NIST SP 800-167](https://csrc.nist.gov/pubs/sp/800/167/final). This release contains fictional metadata, no applications, and no NIST text.

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT). License: LicenseRef-NULLIFY-Attribution-1.0.
