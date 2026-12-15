# SignoffMatrix v0.1.0

Check whether the exact build you intend to ship has recent passing checks or valid independent waivers. SignoffMatrix reads exported evidence only. It does not run CI, publish a release, verify approver identities or contact a service.

Run `python signoff_matrix.py example.json` with Python 3.10+. The demonstration fixture contains one passing check and a documented waiver. For a real review, supply `as_of`, a lowercase SHA-256 `artifact`, and three arrays: `requirements` (gate, owner, max_age_days, waivable), `receipts` (gate, artifact, date, outcome, receipt), and `waivers` (gate, artifact, dates_from, expires, approver, receipt). Dates are YYYY-MM-DD, one row per gate in each array. Outcomes are pass or fail. The waiver start date is inclusive; its expiry date is exclusive. A waiver can cover a fresh failure only when independently approved, never missing, stale or wrong-digest evidence.

JSON output distinguishes passing, waived and blocked gates. Exit 0 permits human review for release, 1 means blocked, and 2 means malformed evidence. Keep exported IDs opaque.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
