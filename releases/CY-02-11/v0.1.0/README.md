# NULLIFY Debian Package Baseline Review v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-02-11. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
On Debian-based systems, export inventory with `dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Status}\n' > inventory.tsv`. Keep a trusted baseline outside the monitored system. Run `python pkgreview.py baseline.tsv observed.tsv`. Exit 0 match, 1 drift/review, 2 error.

## Scope and threat model
Offline comparison of real dpkg package inventory exports for exact installed-version changes, additions, removals, and incomplete package states. Does not establish CVE exposure, version ordering or patch eligibility. No package installation, network requests or host modification.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://manpages.debian.org/trixie/dpkg/dpkg-query.1.en.html
- https://longtable-a5b628e84c-665382-hub.deed.page/

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
