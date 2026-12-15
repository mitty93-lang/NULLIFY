# BootCohort v0.1.0

Review existing Secure Boot flag and TPM measurement evidence for enrolled devices before approving a rollout. This joins the prior flag and PCR parsers into a cohort workflow with an independently pinned baseline, exact saved-evidence hashes, device binding, freshness and owner routing. It does not collect live evidence, read keys, modify firmware, or attest hardware identity.

Linux, Python 3.10+. Run python workflow.py for a synthetic end-to-end demonstration. For actual review run python boot_cohort.py baseline.json receipts.json saved-evidence --baseline-sha256 INDEPENDENT_PIN --as-of YYYY-MM-DD. The demonstration defines the exact schemas and per-device filenames. Use opaque IDs, independently obtained baseline bytes, and authorized offline evidence. An evidence hash matches bytes and does not authenticate a receipt producer. Exit 0 matched, 1 hold for review, 2 invalid evidence. Re-export evidence after approved changes; do not accept drift by replacing the baseline from the same observed device.

This is a partial OF-01-02 enrollment evidence workflow, not measured-boot attestation or automatic enrollment. Included unchanged components: CY-01-02 v0.1.1 commit 19ccb024fd96f5d430fbcb47636393e67b7eb30d and CY-01-04 v0.1.0 commit beccd08b1af63300d37c23f92407f48faa1c2951.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
