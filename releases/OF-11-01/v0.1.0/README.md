# SchemaCustody

Give data owners a queue of sensitive columns that lack classification or an accountable team. `python schema_custody.py inventory.json` accepts a saved column-tag inventory and an organization-defined ordered class list. The greatest required class wins where multiple tags apply. Unknown tags hold the column. This is taxonomy validation, not content discovery: never supply row data. Python 3.10+, standard library. `python workflow.py` shows clean and failing examples. Exit 0 accepted, 1 findings, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
