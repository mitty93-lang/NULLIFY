# GrantWindow v0.1.0

Review saved privileged grant assignments against independently approved time windows and revocations. See standing, expired, unapproved or out-of-window grants and use a newer snapshot to verify a revoked grant is no longer listed. No secrets, session telemetry, live access or permission changes.

Run python workflow.py under Python 3.10+ for a synthetic exercised example. Actual review: python grant_window.py policy.json snapshot.json --policy-sha256 EXPECTED --as-of YYYY-MM-DDTHH:MMZ [--recheck newer.json]. The demo defines exact fields. The active list is the complete saved reported active assignments in the approved realm. An empty list is accepted as a supplied observation, not proof of data completeness. Scope labels are opaque. Independently obtain the exact policy pin and capture using authorized tooling. Exit 0 no findings; 1 review; 2 rejected. A reconciliation pilot for CY-04-04; it does not grant, revoke, broker or monitor privileged access.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
