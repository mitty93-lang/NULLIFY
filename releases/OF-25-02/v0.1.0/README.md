# ProcurementGate v0.1.0

Review whether a supplier's exact bid revision has current control evidence and the matching buyer disposition before acceptance. Missing mandatory evidence blocks readiness; advisory gaps stay visible. The tool works from authorized exported metadata and does not award bids or verify the contents of underlying evidence.

Run `python procurement_gate.py example.json` with Python 3.10+. Replace the demonstration fixture with your own local JSON: as_of, bid, revision, requirements (control, critical, max_age_days), supplier (control, bid, revision, submission, date), acceptance (control, bid, revision, submission, reviewer, decision, date). Use one row per control per array, YYYY-MM-DD dates, and opaque IDs. Decisions are accepted, rejected, or deferred. A review must reference that exact submission and occur no earlier than its submission date.

Exit 0 means no mandatory gap; 1 means blocked; 2 means malformed evidence. This is an evidence reconciliation aid, not a procurement, certification or compliance determination.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
