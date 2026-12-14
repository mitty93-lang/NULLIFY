# PreserveChain v0.1.0

## About
Create and verify a portable checkpoint over already-recorded digital evidence custody events. Investigators can compare a ledger against a previously retained hash and ensure later transfers preserve the original content reference. The package does not collect evidence, copy disks, read evidence contents or authenticate signatures.

## Quick start
Unzip and run `python preservechain.py example.json > checkpoint.json`, then `python preservechain.py example.json --check checkpoint.json` with Python 3.9+. The example builds a checkpoint over three events. Run `python tests.py` for ordered append, changed and truncated ledger comparisons.

## Prepare and retain records
Supply case and ordered events with id, item, event (collected, transferred, verified_copy), time in UTC seconds, holder_from, holder_to, and content_sha256. Initially holder_from is null. Obtain artifact hashes independently before entering metadata; the tool uses those references but never opens content. Save the produced checkpoint somewhere independently controlled. In exact mode deletion or extension fails to match; --allow-extension requires the original prefix to match and accepts later valid events. Exit 0 indicates matching or checkpoint creation, 1 mismatch, 2 malformed ledger or input error. Retain any signed approvals separately. The hash alone does not establish identity, prevent rewriting an unanchored ledger, or establish legal admissibility. Workflow background: [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final).

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
