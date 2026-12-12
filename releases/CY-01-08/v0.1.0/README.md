# NULLIFY Hardware Supplier Evidence Review v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-01-08. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
Create a JSON manifest with the shape `{"components":[{"id":"asset-1","supplier":"supplier-name","serial":"serial-number","part":"part-number","evidence":[{"kind":"origin","path":"origin.pdf","sha256":"<64 hex digits>"},{"kind":"receipt","path":"receipt.pdf","sha256":"<64 hex digits>"}]}]}`. Use trusted recorded SHA-256 digests and actual local evidence files. Run `python suppliercheck.py manifest.json evidence-directory`. Exit 0: records match the selected evidence requirements; 1: review items; 2: invalid inputs. Local report is private.

## Scope and threat model
Checks declared component identity, duplicate records, presence of origin/receipt evidence and matching actual evidence hashes. The selected evidence kinds are project-defined, not a NIST certification. Does not authenticate supplier claims, certify hardware, detect counterfeit components, validate document contents or resist concurrent filesystem changes. Run against a trusted, quiescent evidence directory.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final
- https://csrc.nist.gov/pubs/sp/1326/final

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
