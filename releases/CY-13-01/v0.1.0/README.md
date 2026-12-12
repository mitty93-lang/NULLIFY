# NULLIFY Asset Inventory Reconciliation v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-13-01. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
Export trusted baseline and current inventories into UTF-8 CSVs with headers `asset_id,kind,owner,criticality`. Use stable internal identifiers. Run `python assetreview.py baseline.csv current.csv`. Exit 0: no changes; 1: review; 2: input error. Reports are local and should be kept private.

## Scope and threat model
Read-only comparison of existing asset inventories, identifying additions, omissions, ownership or classification changes and missing metadata. No active discovery, identity inference, network scanning or compliance certification. Supports NIST CSF ID.AM inventory management.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://csrc.nist.gov/projects/cybersecurity-framework/filters

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
