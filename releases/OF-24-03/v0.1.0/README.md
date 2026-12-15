# CustodyApproval v0.1.0

Check the sign-off records of a custody recovery drill. CustodyApproval reports missing approval roles, two roles claimed by one person, coordinator self-approval, and the wrong policy revision. It uses opaque records only and never reads keys, touches production custody, or runs a recovery.

Run `python custody_approval.py example.json` with Python 3.10+. Input is JSON: `policy`, `required_roles`, `roster` (actor to assigned role), and `drills` (drill, policy, coordinator, votes). The coordinator must have the reserved coordinator role. Each vote records role, actor, approved (boolean). Provide at most one vote per required role. Actor IDs are opaque and reviewed locally. A valid drill requires approval by separate people currently listed under each assigned role and the exact policy ID.

Exit 0 all records conform, 1 there are sign-off findings, 2 malformed input. This checks saved attestations and cannot prove identity, authority or execution.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
