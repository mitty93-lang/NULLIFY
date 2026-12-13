# StixBridge v0.1.0 | NULLIFY

**About.** Analysts often receive a STIX bundle that mixes usable indicators with retired, restricted or complex records. StixBridge creates a deterministic local review list of active simple indicators and counts the reasons other records stayed out. It fits open security schemas and interoperability (CY-26-05). The open package lets a security team audit and reuse the transformation without signing in to a threat-intelligence platform.

**Quick start** (Python 3.10+; standard library only):
```sh
python stixbridge.py example-stix.json --as-of 2026-12-03T00:00:00Z
python stixbridge.py example-stix.json --as-of 2026-12-03T00:00:00Z --format csv
python -m unittest -q
```
The included example gives one documentation IPv4 address and reports one expired record. Use `--format csv` for analyst spreadsheets or local imports: rows are on stdout and the attribution and reason summary are on stderr. Every row carries the original indicator ID, source bundle SHA-256, revision and validity. JSON includes the same rows and the summary. Use the result as an analyst review list, not an automated enforcement feed.

**Interoperability.** Input is an authorized local STIX 2.1 JSON bundle (up to 16 MiB and 50,000 objects). The explicit UTC time controls both available revisions and the validity interval: start is inclusive, expiry is exclusive. The latest available revision wins, conflicting current revisions fail closed, and an observed revocation cannot be cleared by a later object in the same snapshot. Records with object or granular markings stay out of the export. The tool accepts one equality on an IPv4, IPv6, ASCII or encoded internationalized domain, or SHA-256 file hash. Compound patterns, other languages and unsupported observables are not simplified. The validation is for this export profile, not a full STIX schema or pattern engine. The tool performs no DNS lookup or network transfer.

Primary reference: [OASIS STIX 2.1 standard](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html). The original fixture uses IANA documentation space and example domain names.

Created by **Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**.
