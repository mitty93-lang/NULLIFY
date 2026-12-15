# OwnerConcord v0.1.0

When asset inventories disagree on who owns a device or application, OwnerConcord shows exactly which record is missing, blank, duplicated, or conflicting. It compares exported records offline and never discovers assets or chooses a correct owner from conflicting evidence.

Run `python owner_concord.py example.json` with Python 3.10+. The example uses demonstration data. Replace it with a JSON object containing `sources`, each with a unique `source` ID and an `assets` array. Every asset row has a stable `id` and an `owner` (opaque ID or null). Compare sources intended to have the same scope. IDs are case-sensitive; normalize them before export. A source can contain duplicate rows; duplicates are flagged even where they agree. An all-empty comparison is invalid.

Exit 0 indicates convergence, 1 a follow-up queue, 2 malformed input. JSON findings include the names of missing or duplicate sources without expanding raw asset data. Keep real outputs private.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
