# NULLIFY Fleet Certificate Inventory Gate v0.1.0 (CY-17-06)

Compare an approved IoT device roster with exported public certificate metadata. Flag devices without current credentials, unrostered devices, expiring certificates, and certificates or public keys shared by more than one device.

```sh
python fleet_certificates.py --roster example-roster.json --export example-export.json --as-of 2026-12-12T12:00:00Z --warning-days 30
```

Python 3.10+, standard library. The roster schema `nullify.iot-roster.v1` has a `devices` array of opaque case-sensitive IDs. The export uses `nullify.public-certificates.v1` and a `certificates` array. Each entry specifies `device_id`, `certificate_sha256` (SHA-256 of certificate DER), `spki_sha256` (SHA-256 of public-key SubjectPublicKeyInfo DER), `not_before` and `not_after`. Use UTC seconds. The audit treats the beginning as inclusive and the end as exclusive. Warning days include the chosen boundary. Exact duplicate inventory rows collapse; conflicting metadata for the same certificate is rejected. The same device can have multiple certificates during renewal.

Use your certificate system's authorized metadata export. The tool does not read PEM files, private keys or secrets, verify signature chains or revocation, perform network requests, or enroll devices. An authoritative roster and complete export are required for operational use. Samples are synthetic.

Exit 0 means no inventory findings. Exit 1 means one or more findings; JSON is still emitted. Exit 2 means invalid input and no partial report. Files are limited to 8 MiB and 25,000 records each. Attribution and errors go to stderr.

Run `python -m unittest -v` to test or `python package.py` to rebuild. [License](LICENSE) · [Attribution](NOTICE).

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
