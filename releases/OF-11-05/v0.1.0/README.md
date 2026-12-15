# AuditShape

Normalize metadata-only database audit exports and verify approved database/action coverage. Run `python audit_shape.py export.json`; `python workflow.py` generates both reviewed input schemas and valid/invalid coverage examples. Use only opaque IDs and aggregate change actions. Unknown fields, including SQL text or usernames, fail validation. Output contains counts, never receipt IDs. Python 3.10+. Exit 0 accepted, 1 gaps, 2 invalid. No network calls or database access.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
