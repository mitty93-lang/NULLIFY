# NULLIFY Secure Boot State Check v0.1.1

Free, attribution-licensed, read-only UEFI Secure Boot state evidence checker for Linux and exported efivarfs evidence on any Python-supported platform. CY-01-02 (partial Secure Boot coverage), supporting OF-01-02 evidence assessment only; measured boot and attestation remain separate objectives.

Created as a NULLIFY project by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Published by Synthicsoft Labs LLC; automated software and test development assisted by ChatGPT using RIVERS Long Table, KAIROS, ATHOS and ALETHEIA methodology. See AUTHORS, NOTICE, CITATION.cff and LICENSE.

## Install and run

Requires Python 3.9+; no third-party packages, accounts, network calls or writes to firmware. Extract the release files to a directory and run:

```sh
python3 bootcheck.py --version
python3 bootcheck.py
python3 bootcheck.py --efivars /path/to/saved/evidence
python3 -m unittest -v test_bootcheck
```

Live collection requires Linux with readable efivarfs; use appropriate authorized read permissions. Exit 0 = expected reported SecureBoot=1 and SetupMode=0; 1 = policy deviation; 2 = unknown (missing, unreadable or malformed evidence). JSON output supports fleet ingestion. A supplied directory is explicitly labeled as such and is not authenticated.

## FAQ and threat model

**Does this prove a machine is free of bootkits?** No. It reads reported flags only; compromised firmware/OS or forged exports can misrepresent them. No TPM quotes, measurement verification, key/database inspection, or malware detection is performed.

**Does it change Secure Boot settings?** No; it opens only two fixed evidence filenames for reading. It never enrolls keys, modifies UEFI variables or reboots a machine.

**What is assessed?** The two one-byte UEFI global flags, with the four-byte efivarfs attributes decoded. Missing or invalid evidence cannot be counted as a pass. Avoid reading untrusted filesystem objects; inspect exported evidence on a trusted analysis host.

## References

- Linux kernel efivarfs documentation: https://docs.kernel.org/filesystems/efivarfs.html
- UEFI specification, Boot Manager: https://uefi.org/specs/UEFI/2.10/03_Boot_Manager.html
- Microsoft Secure Boot requirements: https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/oem-secure-boot
- RIVERS Long Table: https://longtable-a5b628e84c-665382-hub.deed.page/

## Release and reproducibility

Canonical repository: https://github.com/mitty93-lang/NULLIFY
Versioned source: https://github.com/mitty93-lang/NULLIFY/tree/main/releases/CY-01-02/v0.1.1
The public catalogue records the immutable commit link. Verify SHA256SUMS, run tests, then run `python3 package.py` to create a deterministic ZIP of the release files. See TEST-RESULTS.txt for actual qualification. Live firmware qualification is not claimed.

Keywords: UEFI Secure Boot, SetupMode, efivarfs, platform trust, firmware evidence, Linux audit, JSON policy check, open-source defensive cybersecurity.

## Attribution and licensing

NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

This new version uses [NULLIFY Attribution License 1.0](LICENSE), a signature-free AAL adaptation. The CLI displays mandatory attribution on stderr at every invocation, including help. JSON stdout remains machine-readable. Earlier MIT-covered portions retain their historical permissions and notice (LICENSE-LEGACY-MIT); this new combined version carries the attribution license. No signature or key is required. Automated implementation assistance: ChatGPT, using RIVERS, ATHOS, KAIROS and ALETHEIA.

Run `python package.py` to build the deterministic ZIP.
