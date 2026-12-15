# ModelDecision v0.1.0

Before approving a third-party model, make sure each required review is present, passed, independent of the model sponsor, and tied to the same revision. ModelDecision turns existing review receipts into a local decision queue. It does not download, run or evaluate models directly or make an approval decision on your behalf.

Run `python model_decision.py example.json` with Python 3.10+. The included file demonstrates a ready model. Supply `as_of` (YYYY-MM-DD), `models` (model, revision, sponsor, checks), and `evidence` (model, revision, check, reviewer, result, expires, receipt) in JSON. Keep IDs opaque. One receipt per model/check; review results are pass, fail or pending. A review receipt expires at the start of its expiry date. A nonempty review list is required for every model.

Exit 0 means all required records are ready for human decision, 1 means follow-up, and 2 means malformed data. This only verifies relationships in saved metadata and does not authenticate reviewers or validate raw evidence.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
