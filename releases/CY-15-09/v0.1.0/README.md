# NULLIFY Recovery Plan Dependency Review v0.1.0 (CY-15-09)

Review a disaster recovery plan offline. Identify missing dependencies, circular chains, premature starts and services that cannot meet their recovery time objective (RTO).

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Requires Python 3.10 or later. No installation or external dependencies.

```
python recovery_review.py example.json
python -m unittest -v
python package.py
```

The input is a UTF-8 JSON object with a nonempty `services` array. Every service needs a unique `id`, a `depends_on` array of service IDs, and positive integer `duration_min` and `rto_min`. Optional `planned_start_min` is a nonnegative integer. All times are minutes after recovery starts; RTO is a completion deadline, not a duration allowance after a dependency completes. The example intentionally starts the portal too early.

The report calculates earliest finish assuming parallel work and no resource contention. It propagates declared start delays through dependencies when calculating effective finish. It reports missing dependencies and their downstream services. Unresolved services without a missing prerequisite are on or downstream of a cycle. This review does not execute recovery or measure actual recovery time.

Exit 0: no findings. Exit 1: findings. Exit 2: invalid input. Valid reports are JSON on stdout; credit and errors go to stderr.
