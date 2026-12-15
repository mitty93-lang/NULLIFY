# RetentionTransit

Find data stores that can retain a copy beyond an approved lifecycle when it moves through multiple stages. Run `python retention_transit.py flows.json`; `python workflow.py` demonstrates the schema. Each node gives its maximum dwell in days before any transfer or deletion; the report treats transfers as potentially occurring at the end of that dwell. The DAG reports the longest conservative path, not actual observed age. Independent sources start at age zero. Cycles are rejected; use a separately bounded model for looping flows. No user records, deletion or network activity. Python 3.10+. Exit 0 met, 1 overdue path, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
