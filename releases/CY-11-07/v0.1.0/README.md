# NULLIFY Certificate Expiry Review v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-11-07. Free source-available, attribution required. Python 3.10+ standard library and system OpenSSL CLI (3.5.5 tested); Windows/Linux/macOS for supported inputs.

## Purpose and usage
Install Python 3.10+ and the system OpenSSL command-line utility. Run `python certreview.py public-cert.pem another-cert.pem --days 30`. Supply individual public PEM certificates only. Exit 0: all within validity and renewal window; 1: renewal/validity review; 2: input or parsing errors. Tests generate a temporary local certificate and key and delete both; no keys are distributed.

## Scope and threat model
Read-only inventory of certificate fingerprints and validity windows. Does not verify trust chain, identity, revocation, private key possession or deployed TLS security. No network access. Tested with Python and OpenSSL 3.5.5.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://csrc.nist.gov/pubs/sp/1800/16/final
- https://www.nccoe.nist.gov/publication/1800-16/VolB/index.html

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
