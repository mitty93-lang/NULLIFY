# EnclaveReview v0.1.0

Before admitting a confidential computing deployment, reconcile a saved verification batch against a separately approved deployment policy. Review mismatched reference measurements, missing or stale receipts, unexpected verifier IDs and below-floor security versions. No raw attestation quote is accepted or validated. A trusted verification system must independently issue the normalized verdict and its exact file pin; this tool never contacts a cloud or opens a device.

Python 3.10+. Run python workflow.py for original synthetic fixtures. To reconcile approved local records run python enclave_review.py policy.json receipts.json --policy-sha256 APPROVED --receipts-sha256 VERIFIED --as-of YYYY-MM-DDTHH:MMZ. The fixture defines the JSON fields. Use opaque subject and verifier IDs, SHA-256-normalized measurement reference, and an ordered nonnegative TCB release index agreed by your organization's policy/release owners (not a cross-vendor version). For remediation, rerun with a fresh independently pinned verifier batch. Exit 0 meets saved policy; 1 hold; 2 rejected. This is an administrative confidentiality-control pilot, not cryptographic attestation or runtime assurance.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
