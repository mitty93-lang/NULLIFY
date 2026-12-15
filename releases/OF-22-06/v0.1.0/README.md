# UpdateWindow v0.1.0

Check whether scheduled incident updates went out on time and matched the revision approved by the named reviewer. UpdateWindow reads saved metadata offline; it does not send messages, retrieve drafts or verify delivery externally.

Run `python update_window.py example.json` with Python 3.10+. The supplied fixture shows one valid receipt and one open window. For real use, export only opaque IDs and UTC minute timestamps. Input: `as_of`; `windows` (window, audience, owner, start, deadline), `approvals` (window, revision, approver, at), `updates` (window, revision, at, receipt). Each array allows at most one row per window. Dates use YYYY-MM-DDTHH:MMZ. Use one record for each promised update. The window includes both endpoints; update receipt time must be at or after approval. A window still open with no receipt is not marked missed.

Exit 0 means no violations found, 1 means review required, and 2 means malformed evidence. The result is evidence for operational review, not a determination about legal notice obligations.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
