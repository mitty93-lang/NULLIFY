# ScheduleGuard v0.1.0

Compare a saved family screen-time schedule with a separately approved household policy. Find minutes outside intended access windows and times missing from the saved schedule. This is a local planning and verification aid. It does not monitor browsing, contact a device, impose restrictions, record identities or prove a device enforces a schedule.

Python 3.10+. Run python workflow.py for the synthetic reproducible demonstration. Actual workflow: python schedule_guard.py policy.json snapshot.json --sha256 EXPECTED [--recheck corrected.json]. The demo shows exact schemas. Use opaque profile IDs, shared local-clock basis, three-letter weekday and HH:MM window endpoints. A smaller end time wraps to the next day; 00:00 through 24:00 is full-day, and overlapping windows are unioned. Calculations use repeating wall-clock labels, not elapsed time across daylight-saving transitions. A missing profile is not a pass and an empty window list is an explicit no-access schedule. Exit 0 matched, 1 review, 2 rejected. CY-23-04 planning pilot only.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
