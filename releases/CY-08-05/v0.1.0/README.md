# NULLIFY WheelWeave Inspector v0.1.0

**Catalogue entry: CY-08-05 — Software composition analysis.**

## About

WheelWeave examines a Python wheel before it is installed. It shows the distribution name, version, platform tags and declared dependency names, then checks the archive's files against its recorded sizes and cryptographic hashes. Release engineers and reviewers can use it to compare a wheel handed off by another team against their packaging evidence. Publishing the source lets teams reproduce the check on a local workstation without contacting a registry or giving a hosted service the wheel.

## Quick start

Extract the ZIP and use Python 3.11+:

```sh
python make_example.py wheelweave_demo-1.0-py3-none-any.whl
python wheelweave.py wheelweave_demo-1.0-py3-none-any.whl
python -m unittest discover -v
```

The demo reports `wheelweave-demo` version `1.0` and returns `"record_status": "matches"`. It includes the SHA-256 of the whole wheel and the declared dependency name. The example generator refuses to overwrite an existing file.

## Reference

Pass a local, regular `.whl` file. WheelWeave supports Wheel 1.x archives, SHA-256, SHA-384 and SHA-512 RECORD digests, and canonical base64url encodings. It checks all ordinary archive members against RECORD; it labels deprecated signature files separately and does not verify them. It does not install, import or extract the wheel. It reads the byte streams in the archive to verify them. A matching record proves consistency with the included manifest; to confirm origin compare the wheel digest against an independently trusted release digest.

Exit 0 reports a matching RECORD; exit 3 reports missing, extra or changed members; exit 2 reports invalid or unreadable input. Package names and versions remain in the report. Dependency URLs, markers and the full metadata body do not. Limits: 128 MiB compressed, 256 MiB total inflated, 64 MiB per member and 30,000 archive members.

Reference: [Python Packaging Authority wheel specification](https://packaging.python.org/en/latest/specifications/binary-distribution-format/). Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. LicenseRef-NULLIFY-Attribution-1.0.
