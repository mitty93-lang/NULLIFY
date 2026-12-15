# SharingReview v0.1.0

Review saved collaboration sharing defaults and per-workspace evidence against an independently pinned security policy. Flags broad defaults, unknown workspaces, mismatched inherited reports and expired exceptions, then verifies a new corrected export. It does not access email, identities, content or third-party tenants, and never changes settings.

Python 3.10+. Run python workflow.py for the synthetic end-to-end test. Actual use: python sharing_review.py approval.json snapshot.json --sha256 EXPECTED --as-of YYYY-MM-DD [--recheck new.json]. The fixture defines the normalized schema. The four ordered modes are disabled, members, named_guests and public_link. The owner maps platform-specific settings to the effective mode; this tool does not compute provider inheritance rules beyond checking that a claimed inherited mode matches the exported default. Exceptions are exact modes with separate approvers, not unchecked higher ceilings. Expiry day is excluded. Use locally approved exports with opaque workspace, owner and tenant IDs. No anonymity, runtime assurance or provider integration claim. Exit 0 matches or specifically excepted, 1 needs review, 2 invalid evidence. Partial OF-06-05.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
