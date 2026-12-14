# BulletinQueue v0.1.0

## About
Reconcile revised or withdrawn defensive advisories against a team's acknowledgment log before sending them to the patch queue. Analysts can see which notices are new, changed, acknowledged or withdrawn, without treating duplicate exports as new work. Public source and tests document revision handling.

## Quick start
Unzip and run `python bulletinqueue.py example.json` with Python 3.9+. The example shows one changed notice, one new notice and one withdrawal. `python tests.py` verifies the package.

## Prepare the exports
Supply as_of, bulletins, and acknowledgments as UTF-8 JSON. A bulletin has publisher, notice, integer revision, issued (YYYY-MM-DD), status (active/withdrawn), and an opaque internal action_ref. An acknowledgment has publisher, notice, revision and recorded date. Publisher plus notice is the identity. Import the acknowledgment's revision as well as the latest revision. Exact duplicate rows collapse; conflicting versions or ungrounded acknowledgments halt the run. This tool consumes references and review records only; it does not fetch advisories, discover systems, or validate publisher identity.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
