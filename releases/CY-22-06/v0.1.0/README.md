# StatusPack v0.1.0

## About
Create a plain customer incident status draft from already-reviewed service records while keeping private receipt and case IDs out of the text. Incident coordinators can distinguish a missing approval from a public draft without automatically sending or publishing anything. The source makes the wording rules reproducible.

## Quick start
Unzip and run `python statuspack.py example.json --format text` with Python 3.9+. The sample yields a Customer Portal update and withholds a second unapproved receipt. The default JSON also includes a separate internal holds list; share text mode only after review. Run `python tests.py`.

## Prepare records
Supply as_of, services with id and approved public_label, and records with receipt, case, service, observed, stage, impact, approved_for_public and next_update (explicit UTC seconds or null). Stages are investigating, identified, monitoring or resolved; impacts are not_yet_assessed, degraded, unavailable or restored. Only the newest record can be used. An overdue next-update promise is omitted rather than repeated. No details, addresses, claims of attribution or messages to audiences are generated or sent. The tool treats approval as recorded input metadata and does not authenticate it.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
