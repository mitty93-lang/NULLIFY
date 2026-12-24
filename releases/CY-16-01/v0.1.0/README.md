# NULLIFY GRC Desk v0.1.0

**Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC**
https://github.com/mitty93-lang/NULLIFY

A dependency-free local integrated governance, risk and compliance workspace for an owner or authorized reviewer. One persistent SQLite project brings together the control register, policy linkage, evidence review, risk decisions, remediation worklist, executive trends, reports and an independently checkable evidence handoff. Runs from a standard Python 3.10+ installation without a server, cloud account, telemetry or extra packages.

## Start here

Extract the ZIP and run:

```sh
python -B demo.py example-run
```

The fictional community-library workflow opens a project, imports the control and policy inventory, records a risk and assigned action, snapshots the starting metrics, imports a saved evidence document, records the owner's review, closes the action using approved same-control evidence, resolves the risk, snapshots the resulting metrics, and generates a browser-readable report, CSV worklist, board-trend JSON and audit ZIP. Open `example-run/report.html` directly in a browser. One other control and policy remain deliberately incomplete in the demo, so the resulting worklist does not claim everything is ready.

## Operate your project

A single SQLite file contains all project records and evidence bytes. The launch-time author credit is printed to stderr, leaving stdout a JSON result for automation.

```sh
python grcdesk.py --db my-programme.sqlite init "My programme"
python grcdesk.py --db my-programme.sqlite import-register examples/register.json
python grcdesk.py --db my-programme.sqlite evidence-add E1 C-DOC 2026-12-23 examples/retention-note.txt
python grcdesk.py --db my-programme.sqlite evidence-decide E1 reviewer 2026-12-23 "Review completed" approved
python grcdesk.py --db my-programme.sqlite risk-add R1 C-DOC "Retention gap" records 2027-01-15 4 3 mitigate
python grcdesk.py --db my-programme.sqlite action-add A1 R1 "Correct procedure" records 2027-01-10
python grcdesk.py --db my-programme.sqlite action-decide A1 reviewer 2026-12-23 closed --evidence E1
python grcdesk.py --db my-programme.sqlite risk-decide R1 reviewer 2026-12-23 "Owner reviewed closure" resolved
python grcdesk.py --db my-programme.sqlite report 2026-12-23 --html report.html --csv worklist.csv
python grcdesk.py --db my-programme.sqlite snapshot review-1 2026-12-23
python grcdesk.py --db my-programme.sqlite export 2026-12-23 report.zip
python grcdesk.py verify-export report.zip
python grcdesk.py --db my-programme.sqlite verify
```

Run `python grcdesk.py --help` and each subcommand's `--help` for syntax. Reimport a partial register to add/update listed controls or policies while retaining existing IDs and associated evidence. Unknown control links are recorded visibly as gap findings. All creates are exclusive; reports will not silently overwrite existing files.

### Evidence review and routing

A new evidence item is pending and cannot count as current evidence until an explicit approval decision. A subsequent reviewer can reject an item after reopening dependent remediation actions. Freshness uses recorded maximum age, observed date and a seven-day due-soon window. Evidence IDs are unique without regard to ASCII letter case; references retain their canonical spelling. Evidence closure requires approved evidence tied to the same control, reviewed no later than the closure date. The 2 MiB per-file and 16 MiB aggregate limits apply to this first local edition. The application never automatically fetches, scans or monitors hosts.

### Risks, actions and governance

Use `risk-add` for a 1–5 likelihood and 1–5 impact rating; the product orders open risks by their documented ordinal product score, not estimated financial loss. Acceptance requires a named owner/reviewer, note, date and later expiry:

```sh
python grcdesk.py --db my-programme.sqlite risk-decide R1 executive 2026-12-23 "Documented decision" accepted --expires-on 2027-02-01
```

Reopen a resolved risk before changing associated actions. Risk resolution requires at least one action and every linked action explicitly closed by the risk-resolution date. Decision identities are owner-entered labels, not authenticated or digitally signed identity assertions.

### Reporting, portable handoff and integrity

The HTML report includes policy issues, evidence freshness, risk priority, acceptance expiration, action owners and due dates, evidence digests and review outcomes. CSV provides an actionable worklist. JSON carries all report metadata. Save distinct named snapshots and use `compare current previous` for policy, freshness and remediation metric movements; zero denominators are represented explicitly, not as a false score.

Reports use **current saved records** and a chosen date for calendar/freshness calculations. This is not historical reconstruction of earlier rows.

`export` creates a deterministic local report ZIP containing HTML/CSV/JSON, the journal and its member hash manifest. Raw evidence bytes are excluded by default. Explicit `--include-approved-evidence` includes only approved evidence by review date, in a separately indexed byte-exact nested archive. Review the report before sharing; metadata and journal entries can still contain private information. Exports are never sent or uploaded by the application. `verify-export` checks expected members, bounds, hashes and nested evidence hashes without extracting untrusted paths. `verify` checks SQLite consistency, foreign keys, journal chain and saved evidence bytes. The journal is a reproducible consistency record, **not a signed or tamper-proof audit authority**; external backups and organizational access controls remain the owner's responsibility. Copy the closed local database file for backup, preserve original permissions and verify the restored copy.

## Catalog and market fit

Catalog source: pinned master `catalogue/manifest-v0.1.305.json` at main commit `15fde816d4314370b74ec3b3bab9c890cae1742f`. Primary row is **CY-16-01 — Integrated risk management and GRC**, previously unassessed. Related rows: CY-16-02 Security policy and control management, CY-16-03 Compliance automation and evidence collection, CY-16-09 Executive and board cyber reporting, CY-16-11 Security exceptions and remediation oversight, OF-16-01 Outsourced GRC program management (supporting software only), OF-16-08 Compliance evidence operations. The exact selected rows are included in `catalogue-selection.json`; prior row status and published releases are unchanged.

A named public category comparator is ServiceNow Integrated Risk Management: https://www.servicenow.com/products/integrated-risk-management.html and https://www.servicenow.com/products/governance-risk-and-compliance/what-is-grc.html . These identify integrated risk and control workflows, policy/compliance, remediation, evidence and reporting. GRC Desk provides the listed **offline local workflow**, through original implementation and four prior NULLIFY components; it does not claim complete commercial platform parity, cloud service management, organization-scale identity/role management, regulatory feeds, automatic live control testing, third-party continuous monitoring, or an independent audit or certification service.

## Upstream integration and attribution

The shipped files under `upstream/` are byte-exact original NULLIFY public components. The application calls policy_line.evaluate for policy-control gaps, evidence_review.review for explicit reviewer-approved evidence freshness, board_pulse.calc for board snapshot comparison, and evidence_binder.bind for the approved original-byte evidence archive. Source URLs and blob IDs are recorded in PROVENANCE.md. New GRC Desk orchestration, durable state, transitions, report generation, exports and verification are additive. The original release archives and licenses were not changed.

LicenseRef-NULLIFY-Attribution-1.0; see LICENSE-SYNTHICSOFT-ATTRIBUTION. The custom license permits free use, modification and redistribution under its attribution requirements. No third-party dependencies beyond the standard library. No independent compliance certification or actual device qualification is asserted.

## Reproduce tests

```sh
python -B -m unittest -v test_grcdesk
```

The tests create fresh temporary local workspaces and invoke the actual CLI through independent processes, including the complete use journey, expiry, stale/missing evidence, wrong-control and pending evidence refusal, rollback, concurrent conflict, immutable evidence hashes, verified deterministic export, HTML escaping, and journal corruption rejection. No real organizational data is included.
