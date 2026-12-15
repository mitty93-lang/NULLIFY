# MitigationReceipt v0.1.0

Check whether a managed DDoS protection provider's saved case receipts show timely acknowledgment, mitigation and correct escalation ownership. The tool produces a local timeline checklist; it does not generate traffic, configure protection, query networks or test mitigations.

Run `python mitigation_receipt.py example.json` under Python 3.10+. The fixture is a demonstration, not a real incident. Input fields: as_of UTC time, services (service, team, ack_minutes, mitigated_minutes), and cases (case, service, opened, acknowledged, mitigated, team, receipt). Times use YYYY-MM-DDTHH:MMZ. Unrecorded acknowledgment, mitigation and team are null; a mitigation timestamp requires an acknowledgment. Both thresholds are elapsed minutes from opening, and are inclusive. Use opaque labels; do not include addresses, names or incident details.

Exit 0 no exceptions, 1 review necessary, 2 malformed timeline. Pending milestones still within their allowed time are reported as waiting. Receipt authenticity or actual traffic recovery requires separate evidence.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
