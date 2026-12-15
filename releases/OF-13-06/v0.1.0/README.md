# CloseoutQueue v0.1.0

Review which remediation tickets actually have an independent sign-off on the revision that was marked fixed. CloseoutQueue reports closure inconsistencies and overdue work without reading vulnerabilities, running tests, accessing targets, or changing tickets.

Run `python closeout_queue.py example.json` under Python 3.10+. The demonstration input shows one verified close and one current open ticket. Supply `as_of` (YYYY-MM-DD), `tickets` rows (id, owner, due, state, revision, changed), and `checks` rows (id, reviewer, revision, checked, passed, receipt). Use opaque IDs, closed or open, and boolean passed. The changed date is when the candidate fix revision became current. A check must be on or after that date for the same revision, and the reviewer must differ from the owner. One record per ID per array.

Exit 0 no actionable findings, 1 follow-up required, 2 malformed evidence. Sortable output keeps status and evidence references local. No closure occurs automatically.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
