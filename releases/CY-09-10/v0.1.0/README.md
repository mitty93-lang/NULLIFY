# ByteReceipt v0.1.0

Check whether files from a download mirror are the exact release the
publisher sent. ByteReceipt reads explicitly selected local files, checks
sizes and SHA-256 digests against a trusted manifest, and reports missing
or unexpected files. It makes no network requests and runs no artifact.

**Catalogue:** CY-09-10 — Secure artifact and package distribution  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python byte_receipt.py example-manifest.json example-payload.txt

The example reports one verified file. Exit 0 means every planned item
matched with no unexpected files; exit 1 means a discrepancy; exit 2 means
invalid input. Use - to read the manifest from stdin.

## Inputs and verification

Obtain the manifest from a publisher-controlled source independent of the
mirror when possible. It contains release (an identifier) and files (rows
with name, bytes and sha256). Filenames are plain basenames; the manifest
cannot tell ByteReceipt what paths to open. Supply the actual local files
as arguments. Unexpected files are listed without reading their contents.
Do not pass devices or special files. Treat reports about changing files as
an instruction to retry using a stationary snapshot.

Use this check after retrieving a release through a mirror or passing a
set of build assets between teams. It establishes byte equality to the
supplied manifest, not publisher identity or artifact safety. Limits:
2 MB manifest, 1,000 inputs, 8 GiB expected bytes per invocation. Public
code lets recipients verify the rules independently. Run `python tests.py`,
verify SHA256SUMS, and see LICENSE and NOTICE.
