# ServiceTerms v0.1.0

Reconcile one month of managed security service records against downtime allowances. Overlapping outage receipts count once, and missing observation coverage stops a service from passing even when there are no reported outages. The report includes service owners and remaining downtime budgets.

Run `python service_terms.py example.json` (Python 3.10+, no dependencies). The example is a demonstration. Export approved reporting records before running; this tool does not contact providers. It supports elapsed-minute budgets across a complete UTC calendar month, not business-hours calendars or contractual exclusions.

Input includes start/end for the month and arrays plans (service, monthly_budget_minutes, owner), coverage and outages (service, start, end). All times use YYYY-MM-DDTHH:MMZ. Intervals are half-open and clipped to the month. Date boundaries are UTC. No outage records plus verified full coverage means zero recorded outage minutes. Exit 0: within budget and fully observed; 1: breach or incomplete observation; 2: invalid input. Evidence quality depends on the exported records.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
