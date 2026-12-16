# BrandCase v0.1.0

Track an already-filed brand impersonation report from review to recorded request and independently confirmed resolution. The offline queue distinguishes pending requests, reopened cases and overdue checks, and sends no reports. It does not determine impersonation or verify the contents of evidence references.

Run `python BrandCase.py routing.json resolved.json --as-of 2026-12-16` under Python 3.10+. Use pending.json to exercise the overdue follow-up. Examples are fictional. Use only opaque case and evidence references. Route names are independently approved; case events must be chronological and a request never counts as a verified resolution. When a case reopens, set a new review due date in your records if appropriate. Exit 0 all resolved/closed, 1 action required, 2 invalid input. The JSON output shows queue, roles and next actions. Run `python workflow.py` from a clean extraction.

Initial OF-14-03 lifecycle coverage only; no monitoring, browsing, target contact or takedown submission. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
