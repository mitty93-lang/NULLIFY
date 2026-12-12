# NULLIFY File Integrity Monitor v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-02-04. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
`python integrity.py snapshot ./owned-folder baseline.json` creates a new baseline outside the monitored folder. `python integrity.py check ./owned-folder baseline.json` detects changed, added and missing files. Exit codes 0 match, 1 drift, 2 incomplete/error. Baseline snapshots are exclusive-create.

## Scope and threat model
Read-only local SHA-256 monitoring of regular files, with symlink/special-file exclusions reported. Use a stable, trusted filesystem snapshot and protect the baseline externally; concurrent malicious filesystem changes and compromised OS are outside scope. Not an EDR or live monitor.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://www.fedramp.gov/2026/reference/rev5-control-guidance/
- https://longtable-a5b628e84c-665382-hub.deed.page/

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
