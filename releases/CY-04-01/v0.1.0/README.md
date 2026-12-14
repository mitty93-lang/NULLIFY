# FederationReady v0.1.0

## About
Review the evidence for a workforce single sign-on cutover. Identity teams can see which login cohorts need a retest at the current configuration revision, which recovery checks are stale, and which applications have a complete recorded qualification. The package keeps raw credentials, assertion payloads and service endpoints out of scope.

## Quick start
Unzip and run `python federationready.py example.json` with Python 3.9+. The example shows one internally qualified application and another that needs fresh recovery evidence and a test rerun after a revision change. Run `python tests.py`.

## Prepare the evidence
Supply as_of, max_age_days, plan (app, owner, revision, cohorts, recovery_required), and checks (app, cohort, revision, observed, result, receipt). Use the reserved cohort recovery only when requested. Keep opaque identifiers and use YYYY-MM-DD dates. A required cohort needs a passed, current-revision record within the allowed age. A later failed record supersedes an earlier pass. This tool does not attempt logins, contact identity providers, inspect assertion data or change identity configuration. Its qualification applies only to the recorded test coverage.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
