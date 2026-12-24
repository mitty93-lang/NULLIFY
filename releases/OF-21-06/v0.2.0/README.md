# CourseReview Studio v0.2.0 — NULLIFY
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Catalogue OF-21-06, role-based professional training. Local synthetic education administration, not a cyber exercise or an employee evaluation system.

## Purpose and audience
CourseReview Studio helps instructors and administrative workflow designers test a fictional curriculum review process end to end. A workbook set combines course versions, a role roster and declared learning completion rows. The original CourseWeave engine identifies current learning requirements, missing assignments, renewals, reassessment and version updates. The Studio adds immutable versioned intake, local retained reports, explicitly reviewed aggregate evidence, exact replay and portable files. It differs from the prior GRC Desk (general policy/risk/evidence tracking) and Vendor Review Workbench (supplier documentary assessment) by focusing on course administration and lesson planning. It relies on opaque synthetic identifiers prefixed fictional- and stores no real employee information, course content, passwords, device data, network activity or external reports. No training content about offensive security or operational systems is provided. Do not use this product to make decisions about real people.

## Features
- Exact pinned source-file intake for three explicit local inputs, with bounded files, native validation, versioned complete replacement and stale intake rejection.
- Durable SQLite packet history, with exact original bytes, source SHA-256, canonical packed record and contiguous revision numbers.
- Deterministic native review with explicit as-of date and immutable saved result. Aggregate course status counts, total estimated lesson minutes, role coverage and ignored transcript row count; individual rows never appear in reports.
- Explicit digest-bound aggregate review acknowledgment for the current revision; later revisions require their own acknowledgment. Existing approved evidence remains reproducibly verifiable.
- Portable ZIP with JSON, static printable HTML, CSV and manifest. It contains only aggregate synthetic outcomes, source pins and attribution; no underlying roster, transcript, scores or learner identifiers.
- Verify against exact retained local approval and replay the original native engine. This verifies internal consistency, not identity or authenticity. SHA-256 fingerprints are not anonymization or signatures.
- Full unchanged original CourseWeave archive and extracted native source/tests are included, preserving prior rights.

## Installation and preflight
Python 3.10+ with standard-library SQLite. Extract to a new writable directory. All commands run from the extracted root. No third-party packages, account, web server, telemetry or cloud access required.

    python --version
    python -c "import sqlite3; print(sqlite3.sqlite_version)"
    python studio.py --help
    sha256sum -c SHA256SUMS
    python -B -m unittest -v test_studio

On Windows substitute py -3 and Get-FileHash -Algorithm SHA256. Consult the original native README for unchanged source CLI. The integrated workflow uses the exact native implementation only in a local trusted environment.

## End-to-end guided quickstart
From a POSIX shell in a fresh data directory:

    python -B studio.py classroom.sqlite init
    P=$(sha256sum examples/policy.json | cut -d' ' -f1)
    R=$(sha256sum examples/roster.csv | cut -d' ' -f1)
    T=$(sha256sum examples/transcript.csv | cut -d' ' -f1)
    python -B studio.py classroom.sqlite intake 0 2026-12-13 examples/policy.json examples/roster.csv examples/transcript.csv "$P" "$R" "$T"
    python -B studio.py classroom.sqlite review 1 2026-12-13

The original input SHA-256 values are checked before any workspace change. Intake assigns revision 1, returns its packed-byte fingerprint and stores the exact three source-file bytes. Review produces one content-addressed review digest and the aggregate report. For the sample two fictional learners, course A requires one version update; course B has one current requirement and one reassessment. Total estimated course minutes are 45 and 30 respectively. No individual result is included in the exported portfolio.

    DIGEST=$(python -B studio.py classroom.sqlite review 1 2026-12-13 | python -c 'import json,sys;print(json.load(sys.stdin)["review_sha256"])')
    python -B studio.py classroom.sqlite approve "$DIGEST"
    python -B studio.py classroom.sqlite export "$DIGEST" aggregate-review.zip
    python -B studio.py classroom.sqlite verify "$DIGEST" aggregate-review.zip
    python -B studio.py classroom.sqlite list

Open report.html after extracting the review ZIP. It is a static document; no external scripts, resources or links are loaded. actions.csv provides one row per course and observed action. The final column repeats the total estimated minutes for that course; it is not minutes per individual action and should not be summed across repeated course rows. review.json includes aggregate role summaries and exact source fingerprints.

## Realistic revision workflow
Copy examples/transcript.csv to a new path and append a synthetic completion row:

    fictional-learner-a,fictional-course-a,fictional-v2,2026-12-13,100

Compute the new transcript byte hash, then reuse the other two pins and call intake with expected revision 1 and as-of date 2026-12-13. The new packet is revision 2. The native course A aggregate changes from update_version to current while course B remains unchanged. Generate review 2 and acknowledge its new digest before exporting. Previously issued revision 1 evidence remains independently reconstructible from the retained exact source bytes. Existing approval never carries into a new review digest. For future as-of dates, check how native validity windows change. The workflow is for evaluating the data handling mechanics of fictional course records, not giving recommendations for real participants.

## Input, state and architecture
Input is exactly three local regular files, no symlinks, no more than 128 KiB each; maximum 32 roles, 32 courses, 32 skills per course, 1,024 records per CSV and 256 workspace revisions. Every role, course, skill, version and participant ID must match fictional- followed by a bounded opaque identifier. Policy JSON follows CourseWeave's exact roles and courses objects. Each course declares version, skills, passing_score, valid_days and minutes. Roster CSV columns person_id,role_id. Transcript CSV columns person_id,course_id,version,completed_on,score. No free text, real names, email, directories of records, or arbitrary code execution. As-of date uses ISO YYYY-MM-DD. The original native parser validates exact CSV widths and types, roles and course identifiers, deduplicates identical evidence and ignores future/unknown transcript rows. Studio reports ignored count without individual details. The native rules count a valid current-version pass until expiry; later failed retest does not erase an unexpired pass. A passed course counts only once per learner, even when required by multiple declared roles.

    explicit pinned inputs -> immutable packet bytes (SQLite)
                           -> native CourseWeave replay
                           -> aggregate result only
                           -> exact review digest and explicit acknowledgment
                           -> deterministic JSON/CSV/HTML evidence ZIP

All operations first verify a separate committed workspace pin containing exact ordered packet, review and approval row counts and a typed row digest. Additions update the pin atomically in the same transaction. Missing rows, altered values and absent/older unpinned schemas are rejected. This local consistency control detects deletion or alteration that does not also replace the pin; it is not tamper-proof storage, an external signature, or protection against a person rewriting the entire database. All review and approval operations reopen and validate packet history, digest and exact canonical record. Stored reviews replay the preserved original native engine using exact source versions. Approval entries must bind the existing review digest and matching integer revision, and have exactly the reviewed_aggregate disposition. The review must represent the current revision at acknowledgment time. A saved review can be generated for a past revision but cannot newly be approved when stale. Old previously approved evidence is retained. No live training system or any employer record integration is implemented.

## Data storage and recovery
The SQLite file is created exclusively with owner-only permissions where supported. It is not encrypted. Use a local private path, restrict access, and back up with all Studio commands stopped. Contains exact synthetic source bytes and approved reports. Restore a database copy into a fresh path and use list to validate retained history. Portable ZIPs contain aggregate data only and cannot reconstruct the source database; independent exact native replay requires the local saved database and unchanged native source. Native manifests and package SHA must originate from a trusted release. Hashes cannot prove real-world facts or the identity of a reviewer.

## CLI reference
All commands: python studio.py DB COMMAND.
- init — new database, no overwrite.
- intake EXPECTED_REV AS_OF POLICY ROSTER TRANSCRIPT POLICY_SHA ROSTER_SHA TRANSCRIPT_SHA — exact registered source intake. First expected revision 0.
- list — immutable packet revision and hash, saved review digest, revision and reviewed status.
- review REV AS_OF — exact native replay, aggregate output and saved digest.
- approve DIGEST — record reviewed_aggregate on current saved revision, refusing stale or duplicate.
- export DIGEST OUTPUT.zip — approved evidence, exclusive-create output.
- verify DIGEST OUTPUT.zip — replay exact historical inputs and compare all generated bytes without extracting or trusting the supplied archive.

All commands output JSON. Exit code 2 reports malformed input, stale action, corrupted state or unavailable record. No automatic course dispatch, course delivery or message sending.

## Troubleshooting
A hash mismatch means source bytes differ from the declared input pin; recompute the intended hash. Invalid fictional IDs require sanitized synthetic labels. Incorrect CSV header or row width is rejected; compare against included examples. Changing the as-of date changes report semantics and digest. An unknown or stale approval cannot export; list the retained current revision and review it explicitly. Existing output paths are protected. A corrupted review or packet fails consistency validation before any operation; preserve the original database and use a trusted backup rather than modifying the evidence to match. Review package verification requires the saved workspace, not network access.

## Qualification, package and versions
    python -B -m unittest -v test_studio
    (cd native && python -B -m unittest discover -v)
    python package.py ../NULLIFY-CourseReview-Studio-v0.2.0.zip

Integrated tests cover full sample native replay, explicit approval, deterministic bundle, redaction across every ZIP member, stale revision, genuine approved historical replay, wrong pins, fictional-only labels, duplicate intake, bool-version rejection, recomputed corrupt review and approval records, packet digest corruption, deleted latest packet/approval/review/pin and unpinned older-schema rejection. The committed-pin checks prevent deletion of a newer packet from reviving a stale approval. The preserved original thirteen native tests separately exercise CourseWeave's original input and result rules. This integrated release has no LMS or graphical interactive UI qualification; the static HTML report can be opened independently. Exact deterministic packaging from fixed timestamps, sorted approved contents and a source manifest excludes local database, caches and evidence outputs.

Version 0.2.0 adds the complete fictional local review product; independent review corrected deletion detection before publishing. The earlier unpinned staging candidate remains preserved but is not the release. Original v0.1.0 source remains byte-identical in upstream.zip with its original native documentation, test files and licenses. This candidate should be individually reviewed before public indexing.

## Attribution and rights
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. LicenseRef-NULLIFY-Attribution-1.0, exact first-party grant included. Original CourseWeave release OF-21-06 v0.1.0 at commit d67f98a7d1f98f75256249f850ea0fa03701f413, ZIP SHA-256 982a3b945e7abd632534ada965c414e1090183bc110d5040803fd7381b36b94f. The complete original source package and notices are preserved. No changes to earlier public release, no external distribution, active security work, or commerce.
