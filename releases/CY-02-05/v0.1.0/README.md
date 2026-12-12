# NULLIFY Systemd Service Hardening Review v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-02-05. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
On a systemd host, export a service using `systemctl show --all -p NoNewPrivileges -p PrivateTmp -p PrivateDevices -p ProtectSystem -p ProtectHome -p ProtectKernelTunables -p ProtectKernelModules -p ProtectControlGroups -p RestrictSUIDSGID -p RestrictRealtime SERVICE.service > service.txt`. Run `python servicecheck.py service.txt`. Exit 0 matches selected baseline, 1 review, 2 missing/error.

## Scope and threat model
Evaluates actual exported systemd service properties against an explicit conservative hardening baseline. Some services legitimately need less restrictive settings; findings are review items, not confirmed vulnerabilities. No runtime isolation checks, changes, service restarts or privilege elevation.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
- https://longtable-a5b628e84c-665382-hub.deed.page/

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
