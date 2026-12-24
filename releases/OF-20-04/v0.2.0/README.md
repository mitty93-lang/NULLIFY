# NULLIFY Policy Calendar Studio v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose and intended users
Policy Calendar Studio is an offline fictional document-quality review workbench for instructors, administrative workflow designers and editorial teams testing a periodic document-review lifecycle. It turns declared document versions, fictional owner and reviewer labels and exact recorded review dates into a versioned review queue with reproducible due dates, unresolved approval states and a portable all-day calendar file. No security controls, device data, real individuals, employee judgments, legal compliance determinations, access decisions, contacts, scheduling, notifications or external operations are implemented.

Primary catalogue OF-20-04: governance cadence and policy review; supporting OF-20-08: local deadline calendar rendering. The prior original PolicyCadence engine computes independent exact-version review dates; the original Obligations module formats explicit date records. This additive local product is distinct from GRC Desk's wide policy/risk/evidence register, Vendor Review Workbench's vendor reviews and CourseReview Studio's training completion accounting. Its scope is specifically document revision review schedules, with no policy drafting, execution, enforcement or legal advice.

## Full feature set
- Intake exact SHA-256-pinned fictional-only JSON, retain raw source bytes and immutable numbered versions; expected current revision prevents stale writes. A version belongs to one frozen fictional programme identity.
- Original native PolicyCadence computes missing, stale revision, same-owner, overdue, due-today and current approval states, and calendar-month dates including month-end clipping.
- Feed only actual dated rows to the original native Obligations formatter. Missing/invalid review evidence remains visibly unscheduled; no invented dates. The calendar output uses only fictional policy IDs for titles and stable hashed event identifiers, excluding owner, reviewer, evidence IDs or raw input.
- Save deterministic dated review results, content-addressed review digests and explicit current-revision aggregate acknowledgment. Old approved evidence remains verifiable; a new revision needs its own review and acknowledgment.
- Export a reproducible ZIP containing review.json, printable static review.html, schedule.csv, review-calendar.ics and SHA256SUMS. It is a local draft calendar file, not a live calendar or scheduled task.
- Verify the entire ZIP against the retained approved review after replaying both native engines from exact source bytes, not merely checking a supplied manifest.
- A separately committed count and typed ordered-row digest seal validates all packet, review and approval records before every action. Atomic reseal when appending prevents deletion from reviving stale review. A person who replaces the whole database and seal is outside this local consistency scheme; it is not tamper-proof storage or identity authentication.
- Exact original source archives, original test suites, licenses, notices and native examples are retained separately under native/.

## Installation and preflight
Python 3.10+ standard library and SQLite. Extract the ZIP into a fresh writable directory. No administrator privileges, installs, account, browser or network required.

    python --version
    python -c "import sqlite3; print(sqlite3.sqlite_version)"
    python studio.py --help
    sha256sum -c SHA256SUMS
    python -B -m unittest -v test_studio

Windows users can substitute py -3 and Get-FileHash -Algorithm SHA256. Verify the external trusted package digest and included manifest before use. Runtime is local and one trusted operator; this is a fictional administrative workflow.

## Executable full workflow
From the extracted directory in a POSIX shell:

    python studio.py editorial.sqlite init
    PIN=$(sha256sum example.json | cut -d' ' -f1)
    python studio.py editorial.sqlite intake 0 example.json "$PIN" 2026-02-28
    python studio.py editorial.sqlite review 1 2026-02-28 30

The sample contains only fictional document labels: style guide, index guide, proof guide and layout guide. On February 28 2026, a January 31 monthly approval clips to February 28 and is due today; a February 15 two-month review is due April 15. One same-owner review and one missing approval remain unresolved, with no calendar event. Thus the output has two dated rows, two unresolved rows and two calendar events. The held count is 2, not an independent finding about any real organisation. Review creates a content-addressed digest and prints the schedule.

    DIGEST=$(python studio.py editorial.sqlite review 1 2026-02-28 30 | python -c 'import json,sys;print(json.load(sys.stdin)["review_sha256"])')
    python studio.py editorial.sqlite approve "$DIGEST"
    python studio.py editorial.sqlite export "$DIGEST" editorial-review.zip
    python studio.py editorial.sqlite verify "$DIGEST" editorial-review.zip
    python studio.py editorial.sqlite list

Extract the review ZIP locally and open review.html or schedule.csv. The calendar file is a portable local review draft; no automatic import or external notifications. Review acknowledgment acknowledges the documentary review, not that every item has passed. Its unresolved rows remain explicit.

## Realistic revision exercise
Copy example.json to example-revised.json and append this invented approval row to approvals:

    {"policy":"fictional-proof-guide","revision":"fictional-v1","approver":"fictional-team-b","approved_on":"2026-02-28","evidence":"fictional-ack-d"}

Register the new snapshot with expected revision 1 and exact revised SHA:

    python studio.py editorial.sqlite intake 1 example-revised.json "$(sha256sum example-revised.json | cut -d' ' -f1)" 2026-02-28
    python studio.py editorial.sqlite review 2 2026-02-28 30

The new review shows three dated items and one unresolved remaining, while the earlier approved review and PDF-printable HTML remain exact historical records. To export revision 2 explicitly acknowledge its digest. The previous acknowledgment cannot be used on a new review. Calendar UID values are derived by the original calendar engine from the stable fictional programme and policy label, so repeated previews of the same sequence retain stable identifiers; no actual calendar is synchronized.

## Data model and architecture
Each input has exactly programme, policies and approvals. Every programme, policy, owner, revision, approver and evidence label starts with fictional- followed by an opaque bounded label. No free-text names, sensitive metadata or personal details. Policy rows: policy, owner, revision, cadence_months integer 1–120. Approval rows: policy, revision, approver, approved_on ISO date, evidence. Up to 128 records per list, 128 KiB source, 128 retained packet/review/approval rows. Duplicate policies/approval keys and out-of-scope approval labels are rejected by the native engine. Future approvals invalid. Independent approval means distinct declared fictional owner and reviewer IDs; no identity authentication. An exact matching current revision with independent approval produces its next due date, including shorter-month clipping. Calendar windows 0–366 integer days produce due_today, overdue, upcoming or later for dated entries.

    explicit fictional source + SHA -> immutable exact source version
                                  -> native cadence audit
                                  -> native date/calendar formatter
                                  -> saved review + explicit acknowledgment
                                  -> aggregate dated queue + static HTML/CSV/ICS ZIP

SQLite contains exact raw source bytes, raw hash, canonical review bytes, calendar bytes and explicit review acknowledgement. A separate workspace seal protects exact typed ordered row values and counts; all reads and writes validate it and native results. New appends atomically reseal. Retained review snapshots are replayed against exact original input bytes and as-of date/window; older acknowledged output retains historical status. This is not a service, multi-user system, or tamper-proof audit record. No external calendar APIs.

## CLI reference
All commands: python studio.py WORKSPACE.sqlite COMMAND.
- init: new local workspace, no overwrite.
- intake EXPECTED_REV SOURCE PIN AS_OF: submit complete new fictional snapshot. First expected rev 0. Source raw hash verified; native input evaluated against explicit as-of date before insert.
- list: packet revision/hashes and saved review IDs/revisions/acknowledgment status.
- review REV AS_OF WINDOW_DAYS: produce exact native queue and calendar; save by content hash. Dates are ISO YYYY-MM-DD. Status output includes held and unscheduled rows.
- approve REVIEW_SHA256: acknowledge the current revision's exact saved review, reject stale or repeated acknowledgment.
- export REVIEW_SHA256 OUTPUT.zip: portable approved report, exclusive-create. No direct calendar import.
- verify REVIEW_SHA256 OUTPUT.zip: independently replay exact retained workspace and compare archive bytes. No input archive extraction.

All successful actions emit JSON. Exit code 2 means invalid input, corrupt workspace, stale action, unknown report or existing protected path.

## Configuration, storage and recovery
Database path supplied explicitly; owner-local SQLite permissions 0600 where supported, unencrypted. Use a private directory and keep source documents synthetic. Back up after closing all Studio processes. Restore a backup into a fresh path and run list to check its committed state. Exported ZIP includes no raw document approval or owner labels; it is not sufficient to recreate the database. To independently replay native initial sources, keep the workspace and verified source package. The local seal detects missing rows or altered retained content; it cannot detect replacement of the entire database and seal. Calendar and source hashes are integrity identifiers, not anonymization or signatures.

## Troubleshooting
If pin mismatch, recompute the intended exact file hash. If a fictional label is invalid, consult sample grammar rather than using actual identities. Invalid date or cadence should be corrected in a new input revision. Missing/stale/self-review items intentionally have no calendar entries; make a complete valid fictional approval record and submit a new version. If acknowledgment is stale, inspect the current revision and review it explicitly. If the output exists choose a new path. On seal failure, retain the failing database and restore a trusted backup; modifying records to bypass validation would undermine evidence. No automatic repair or calendar sync exists.

## Qualification and versions
    python -B -m unittest -v test_studio
    (cd native/cadence && python -B tests.py)
    (cd native/calendar && python -B -m unittest discover -v)
    python package.py ../NULLIFY-Policy-Calendar-Studio-v0.2.0.zip

Integrated suite tests actual fixture review, month-end clipping, two native calendar events and unresolved omissions, scoped privacy of all ZIP members, acknowledgment before export, previous approved report replay after new revision, future stale rejection and deleted-packet/approval/pin detection, exact rehashed forged native results rejection, Boolean version/window rejection and fictional-only input. Original 3 cadence and 8 calendar native tests unchanged; no real calendar, security, legal or graphical reader interaction tested. The static report is printable HTML. Package uses deterministic sorted filenames, fixed timestamps and DEFLATE; original exact source fixtures remain; generated workspace and exports excluded.

Version 0.2.0 is first integrated studio under OF-20-04. Original native v0.1.0 artifacts retained and unmodified. Candidate for independent review before public indexing.

## Creator and rights
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Canonical LicenseRef-NULLIFY-Attribution-1.0 included and exact original LICENSE/NOTICE retained. Upcoming and due labels are derived from synthetic inputs only; no independent certification or external service. Original primary package OF-20-04 source commit da67f8c49d6b337b9cb86e1e0d5d7fee9d65595a SHA bcb276443c85c6426c11f1bbf38460b9fcb19ba6613d764196d2156f254c53cd. Supporting OF-20-08 commit 78a05381bdc9a294b8ae0cc3d201ea625ea2982b SHA 763145fae45888f174f5c8a8b9de8da3f9280cf2c34907db043c7e81e1fef29a. Exact ZIPs and source members included. No publication or external work performed in this candidate.
