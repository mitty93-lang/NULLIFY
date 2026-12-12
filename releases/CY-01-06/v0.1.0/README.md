# NULLIFY Firmware Inventory Drift Check v0.1.0

Compare real fwupdmgr JSON inventory exports against a trusted same-device baseline.

Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Publisher: Synthicsoft Labs LLC. Automated development assistance: ChatGPT. Methodology: RIVERS Long Table, KAIROS, ATHOS, ALETHEIA.

## Install and run
Python 3.9+; no external Python dependencies. Run from the extracted directory.

```sh
fwupdmgr get-devices --json > current.json
python fwinventory.py baseline.example.json current.example.json
python -m unittest -v test_tool
python package.py /path/to/output.zip
```

Exit codes: 0 match, 1 drift, 2 invalid or unavailable evidence. JSON results on stdout; attribution and input errors on stderr.

## Threat model and limitations
Firmware version equality only; no version ordering, CVE lookup or update authentication. Use a baseline from the same authorized system and fwupd version; a changed DeviceId may appear as added/missing. JSON can contain sensitive inventory information; keep actual evidence local. Trust the baseline and acquisition path; untrusted input is parsed but never executed. The tool does not modify firmware, access remote targets or attest authenticity.

## FAQ
Does a match prove a device is uncompromised? No. It means the compared fields match the supplied baseline. Does it need a service account? No. Does it flash firmware? No.

## References
- https://github.com/fwupd/fwupd/blob/main/src/fwupdmgr.md
- https://www.nist.gov/publications/platform-firmware-resiliency-guidelines

License: `LicenseRef-NULLIFY-Attribution-1.0`; see LICENSE. Source: https://github.com/mitty93-lang/NULLIFY/tree/main/releases/CY-01-06/v0.1.0.
