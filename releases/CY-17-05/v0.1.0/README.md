# FirmwareLedger v0.1.0

See which embedded firmware builds still need review before release.
FirmwareLedger compares supplied image digests and production settings with
your approved model and version inventory. It does not access devices or
read, flash, inspect, or execute firmware images.

**Catalogue:** CY-17-05 — Embedded device hardening  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python firmware_ledger.py example.json --fail-on-issues

The example reports an image with debug enabled where policy requires it
disabled. The optional flag exits 1 if an image needs review or an approved
version has no matching export. Invalid input exits 2. Otherwise a valid
report exits 0. Use - as filename to read stdin.

## Inputs and output

Supply rules and images arrays. Each rule has model, version, sha256,
debug_enabled, secure_boot and rollback_protected. Each image has those
fields plus id; setting values may be null when an export omits them.
Compare exact model and version IDs and use digests computed independently
by your authorized build process. A missing setting is reported separately
from a mismatch. Duplicate rules and image IDs are rejected. Limits: 24 MB
and 50,000 rows in each array.

Use it to prepare a vendor handoff or pre-release check. The report checks
submitted metadata and is not evidence that a device enforces these
settings. Public code makes the check reproducible. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
