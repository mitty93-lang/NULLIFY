# NULLIFY Exception and Remediation Gate v0.1.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Developed with Clueweld (ChatGPT). Catalogue entry CY-16-11.

Check an exported security exception register before a risk review or deployment decision. The offline command returns an ID-only result per record, a count of blocked records, and counts by finding. It does not open evidence references or change the register.

```sh
python exception_gate.py example-register.json --as-of 2026-12-12 --warn-days 7
python -m unittest -v
python package.py
```

Use Python 3.10 or newer. The example has one blocked record and exits 1. Exit 0 means no blockers; exit 1 means at least one blocker; exit 2 means invalid input or a read error. Warnings alone do not block. Attribution and errors go to stderr; reports go to stdout.

The register is a nonempty UTF-8 JSON array up to 8 MiB. Each record needs a unique `id` and `state` (`open`, `pending` or `closed`). Use organizational identifiers consistently for `owner`, `approver` and `verified_by` so separation checks work. Nested `approval` fields are `approver`, `approved_on`, `expires_on` and `evidence`. Nested `remediation` fields are `due_on`, `completed_on`, `evidence` and `verified_by`. Dates use YYYY-MM-DD. Evidence values are reference strings, not credentials or document contents. An approval or due date holds through its stated calendar date. Pending and open records require current approval evidence; closed records require dated completion, evidence and an independent verifier. The output records missing inputs as blockers and rejects malformed input as a whole. An evidence reference in the register does not establish the contents or authenticity of that evidence.

The included register is a test example. [License](LICENSE) · [Notices](NOTICE) · [Test evidence](TEST-RESULTS.txt).
