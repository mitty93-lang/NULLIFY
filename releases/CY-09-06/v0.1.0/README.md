# BuildDiff v0.1.0

Compare two independent ZIP builds and see whether changed files, timestamps,
compression settings, or archive ordering account for the difference.
BuildDiff reads ZIPs locally without extracting or running their contents.
It helps maintainers and release engineers investigate reproducible builds.

**Catalogue:** CY-09-06 — Reproducible builds and binary provenance  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the package and run:

    python build_diff.py build-a.zip build-b.zip

To generate example ZIPs, run `python examples.py` first. The example reports distinct whole-archive SHA-256 hashes and a timestamp
difference for app, with no changed file content. Output is JSON. Exit 0
means identical bytes, 1 means different bytes and 2 means unreadable or
unsupported input. Byte differences not explained by the surfaced metadata
still return 1, such as different compressed representations of identical
members. It does not certify build signatures or compiler trust.

Works on ordinary ZIP files within 512 MiB compressed/uncompressed each
and at most 50,000 members. Duplicate paths, traversal names, encrypted
entries and unsupported members are rejected. Output contains filenames,
so review it before sharing proprietary build reports.

Open source lets release maintainers audit exactly how comparisons are
made. Run `python tests.py` for checks; verify SHA256SUMS and see LICENSE
and NOTICE for attribution and distribution.
