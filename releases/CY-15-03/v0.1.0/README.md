# BlockReceipt v0.1.0

Find where two local evidence copies differ without printing their
contents. BlockReceipt compares explicitly selected ordinary files,
reports whole-file hashes and changed block ranges, and alters neither
copy. It does not open raw devices or collect evidence.

**Catalogue:** CY-15-03 — Endpoint, memory and disk forensics  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python block_receipt.py sample-a.txt sample-b.txt

The sample reports one differing block and exits 1. Identical copies
exit 0. Invalid file, changing input or I/O error exits 2.

## Inputs and report

Give two ordinary local files, each no larger than 8 GiB. Use completed,
read-only forensic copies in your authorized workspace. By default the
tool compares 65,536-byte blocks. Set --block-size to another power of
two from 4,096 to 4,194,304. Changed ranges start at the inclusive block
offset and end at the exclusive byte boundary. A range pinpoints blocks,
not necessarily every byte within them. Use --max-ranges (1–10,000)
to bound output; omitted ranges and all changed blocks are still counted.

The JSON includes hashes and lengths but no file contents or names.
BlockReceipt checks for common changes to open files during the read.
It cannot establish chain of custody or make a live filesystem stable.
Public code makes size, hash and range calculations reproducible. Run
`python tests.py`, verify SHA256SUMS, and see LICENSE and NOTICE.
