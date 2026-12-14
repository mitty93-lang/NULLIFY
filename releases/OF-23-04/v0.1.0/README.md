# RestoreLedger

Verify that a standalone SQLite backup is structurally sound and that approved table counts match expected business data. Run `python restore_ledger.py restored.sqlite plan.json` (Python 3.11+, standard SQLite module). Supply a trusted JSON object mapping table names to expected row counts, e.g. `{ "orders": 10 }`. Exit 0 passes, 1 count differs or table missing, 2 invalid input, unreadable/corrupt DB, or sidecar present. Never use a live DB or a copy requiring WAL/SHM/journals. Row-count agreement is not row-level equality. Usage verification: `python workflow.py`. Unit tests: `python tests.py`.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
