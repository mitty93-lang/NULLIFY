# CheckoutScriptLedger v0.1.0

Compare your approved payment-page script inventory against a saved observation. You get a review list for unexpected, missing and changed scripts, with documented digest transitions separated from unexplained changes. It never fetches, analyzes or executes scripts.

Extract the archive and run `python checkout_scripts.py example.json` with Python 3.10+. The included data demonstrates one unchanged script and an approved replacement; use your authorized inventory and observations for real review. Each input row identifies a unique page and script slot with an opaque label, not a URL. Digests must be lowercase SHA-256 hex. The snapshot includes `as_of` (YYYY-MM-DD), `baseline`, `observed` and `approvals`. Baseline/observed rows take page, slot and digest. Approvals take page, slot, previous, new, approval_id and expires_on. An approval covers only that transition up to but excluding expiry, never additions or removals.

Exit 0 means all observations match or carry an active exact approval; 1 means review needed; 2 means invalid input. A catalogue evidence aid, not a compliance determination or completeness check on external observations.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
