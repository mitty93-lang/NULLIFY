# NULLIFY Medical Device Lifecycle Register Review v0.1.0 (OF-17-04)

Review a local inventory export for expired or upcoming support dates, missing update ownership, and overdue or unassigned corrective actions. This is a register review; it does not connect to devices or make clinical, update, or compliance decisions.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Python 3.10+; no dependencies.

```
python lifecycle_review.py example.json --as-of 2026-12-12
python -m unittest -v
python package.py
```

Use a UTF-8 JSON object with a nonempty `devices` array. Each device has a unique `id`, an `update_owner`, a `support_through` date, and an `actions` array (empty is valid). Each action has a unique `id` within its device, `status` of `open` or `closed`, an `owner`, and a `due_on` date. Missing owners and dates become findings where applicable. Use YYYY-MM-DD. Support is active through the supplied date. Dates on the report day are due today, not overdue. The forward window includes both the report day and the last day; set it with `--window` (default 30 days). Use device aliases in shared exports and omit patient data.

Exit 0: no findings; 1: findings; 2: invalid input. JSON results go to stdout; attribution and errors go to stderr.
