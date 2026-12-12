# NULLIFY Tabletop Decision Ledger Review v0.1.0 (OF-21-03)

Reconcile the decisions a tabletop exercise was meant to cover with the decisions people recorded. The report identifies missing decisions, missing evidence references and overdue follow-ups. It reads a local ledger and does not run an exercise or open linked evidence.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Python 3.10+; no external dependencies.

```
python tabletop_review.py example.json --as-of 2026-12-12
python -m unittest -v
python package.py
```

The UTF-8 JSON input contains `required_decisions` and `recorded_decisions`. Each row has a unique `id` within its array. A recorded decision has an `outcome` of `made` or `deferred`, an `owner`, and an `evidence_ref` such as an exercise notes ID. A deferred decision needs a `follow_up` with `status` (`open` or `closed`); an open follow-up needs an `owner` and a `due_on` date (YYYY-MM-DD). An action due on the report date is not overdue. The included example intentionally contains one overdue action.

Exit 0: no findings. Exit 1: findings. Exit 2: invalid input. JSON reports go to stdout; attribution and errors go to stderr.
