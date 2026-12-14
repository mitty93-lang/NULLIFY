# RetireReceipt v0.1.0

RetireReceipt tells IT asset disposal teams which items have enough recorded evidence for a custodian to review and which must be held. It reconciles an approved inventory, dated custody transfers, and separate verification and validation decisions. It does not operate any media or create a certificate.

## Start here
Run `python retire_receipt.py example.json` with Python 3.10 or newer. The bundled example is fictional. For a real batch, omit serial numbers and personal names where internal opaque IDs are sufficient. Capture standard output as the handoff report. Run `python tests.py` to repeat qualification.

## Input and output
The example presents the exact schema. Asset IDs must be unique in each list. Enter transfers in recorded order and use UTC timestamps with seconds. The first sender must be the registered custodian, each receiver must hand to the next sender, and the final receiver must be the approved receiving custodian before the reported work. Record separate operator, verification and validation identifiers, outcome and timestamps. The distinct reviewer rule is this tool's conservative policy, not a universal requirement of the reference. Enter the SHA-256 reported for your evidence; the program checks its format and includes it as a pointer, without opening or authenticating the evidence file.

Exit 0 means every asset is ready for custodian signoff, 1 means one or more records were held, and 2 means invalid input without a decision. No output means no recommendation. Verify source record authenticity and evidence before signoff. Never infer sanitization from this report alone. Unlike the earlier CY-11-15 inventory/completeness utility, this is a multi-transfer per-asset service reconciliation and independent decision gate. No third-party dependencies, network access, deletion, wiping, or device operations.

## Reference
[NIST SP 800-88 Rev. 2, Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final) informs the separation between verification and validation. This is original administrative software, not a NIST certificate or compliance determination.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
