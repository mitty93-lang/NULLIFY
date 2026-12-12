# NULLIFY Entitlement Review Queue v0.1.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Development assistance: Clueweld (ChatGPT). Catalogue objective CY-04-10.

Turn an approved role baseline and an effective entitlement export into a CSV work queue. Import the result into a spreadsheet or access-review workflow to assign each difference for human review. The tool runs offline and never changes permissions.

```sh
python entitlement_queue.py example-baseline.json example-entitlements.csv > review-queue.csv
python -m unittest -v
python package.py
```

Python 3.10+, standard library only. Input files must be UTF-8 and at most 8 MiB each. The JSON baseline has a `roles` map from each role to an array of `[resource, permission]` pairs, and a `principals` map from each in-scope principal to its approved roles. An empty role list means no access is expected. The CSV export header is `principal,resource,permission` in that order. Identifiers are case-sensitive and start with an ASCII letter or digit; periods, underscores, colons, at-signs, slashes and hyphens are also allowed after the first character. The tool handles at most 250,000 role bindings before deduplication.

The CSV queue contains only differences, sorted by principal and grouped by review label. `review_unexpected_access` means the export contains a grant not in the baseline. `review_missing_access` means an expected grant was absent from the export. `investigate_unmapped_principal` means the export names a principal missing from the approved roster. A missing roster entry is not a recommendation to revoke. Use exports scoped to the reviewed system; the inputs must already reflect effective permissions. The tool does not infer group inheritance, allow/deny evaluation, or permissions omitted from the export.

Exit 0 means the queue was generated, even when it contains tasks. Exit 2 means an input failure; no partial queue is emitted. Attribution goes to stderr.

[License](LICENSE) · [Notices](NOTICE) · [Tests](TEST-RESULTS.txt)
