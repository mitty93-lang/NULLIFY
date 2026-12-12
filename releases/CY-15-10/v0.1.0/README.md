# NULLIFY ZIP Restore Verification v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-15-10. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
Run `python restorecheck.py backup.zip restored-directory` after a separate, trusted restore procedure. Exit 0: all regular archive members match; 1: discrepancies; 2: invalid or unsupported input. Use a trusted backup, an isolated, quiescent restored tree, and an updated Python runtime. Reports contain file paths and digests; keep them private. No files are extracted or modified.

## Scope and threat model
Validates content and sizes against an existing ZIP backup, within 10,000 entries and 2 GiB declared content. Does not prove authenticity, completeness of source backup, absence of extra restored files, metadata fidelity, service recovery or immutability. Not designed to resist concurrent filesystem mutations; run on a quiescent copy. Directory entries alone are not checked.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
