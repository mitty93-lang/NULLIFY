# AttachmentShelf v0.1.0

## About
Inventory attachments in a saved raw email before deciding what needs manual review. Preserve content hashes and decoded sizes without printing attachment filenames, bodies, recipients, or sender details. The package opens no attachment and sends no email.

## Quick start
Unzip and run `python attachmentshelf.py example.eml` with Python 3.9+. The example contains a five-byte marker that cannot run. It yields filename and header review signals, not a malware verdict. Run `python tests.py` for the positive and malformed fixtures.

## Prepare and interpret
Use a local UTF-8-compatible RFC 5322/MIME message export in EML form, at most 8 MiB. Ordinary named MIME leaf parts and declared attachments are decoded only in memory; embedded messages and multipart attachments are reported separately. Archive indicators are recognition only; archives are never unpacked. A header or extension is a review cue. Unclassified content is not certified safe. JSON output gives part numbers, coarse type, flags, size and SHA-256. Sensitive hashes remain internal evidence. Invalid MIME or unsupported transfer encoding exits 2.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
