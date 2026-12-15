# DirectoryRestore v0.1.0

Compare an authorized saved directory restore snapshot with an independently pinned recovery checkpoint. Highlight missing or extra objects, unexpected enabled states and broken opaque references, then verify a newer restore snapshot in the same scope. It never connects to an identity provider, reads credentials, restores objects or assesses privileges.

Python 3.10+. Run python workflow.py to reproduce the synthetic end-to-end fixture. The CLI is python directory_restore.py baseline.json restored.json --baseline-sha256 EXPECTED --as-of YYYY-MM-DD [--recheck later.json]. The workflow shows exact schemas. Opaque object kinds: person, group, service. Export only opaque IDs, type, enablement and abstract references. Do not export PII, permissions, raw records or secrets. Get the exact baseline checksum independently from the recovery owner. This compares saved assertions, not directory authenticity or all identity controls.

Exit 0 expected state, 1 review, 2 rejected. Preserve original capture and correct via the authorized recovery team; use a strictly newer snapshot for recheck. Partial CY-04-07 coverage.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
