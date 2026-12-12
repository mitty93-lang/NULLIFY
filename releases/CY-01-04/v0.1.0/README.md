# NULLIFY TPM PCR Baseline Check v0.1.0

Compare saved TPM PCR measurement exports against trusted same-platform reference values.

Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Publisher: Synthicsoft Labs LLC. Automated development assistance: ChatGPT. Methodology: RIVERS Long Table, KAIROS, ATHOS, ALETHEIA.

## Install and run
Python 3.9+; no external Python dependencies. Run from the extracted directory.

```sh
tpm2_pcrread sha256:0,2,4,7 > current.txt
python pcrbaseline.py baseline.example.txt current.example.txt
python -m unittest -v test_tool
python package.py /path/to/output.zip
```

Exit codes: 0 match, 1 drift, 2 invalid or unavailable evidence. JSON results on stdout; attribution and input errors on stderr.

## Threat model and limitations
Supports the documented tpm2_pcrread bank/index/value subset, not general YAML. PCR drift can follow legitimate updates or configuration changes. No TPM quote validation, nonce verification, event-log replay or remote attestation. Do not treat a match as evidence of absence of compromise. Compare identical selections and use a trusted acquisition and baseline. Trust the baseline and acquisition path; untrusted input is parsed but never executed. The tool does not modify firmware, access remote targets or attest authenticity.

## FAQ
Does a match prove a device is uncompromised? No. It means the compared fields match the supplied baseline. Does it need a service account? No. Does it flash firmware? No.

## References
- https://tpm2-tools.readthedocs.io/en/stable/man/tpm2_pcrread.1/
- https://www.nist.gov/publications/platform-firmware-resiliency-guidelines

License: `LicenseRef-NULLIFY-Attribution-1.0`; see LICENSE. Source: https://github.com/mitty93-lang/NULLIFY/tree/main/releases/CY-01-04/v0.1.0.
