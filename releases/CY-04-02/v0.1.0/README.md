# FactorBridge v0.1.0

See who needs to enroll an approved sign-in method before a passkey or MFA
rollout. FactorBridge compares an enrollment export with your policy and
temporary exceptions, without signing in or handling authentication secrets.

**Catalogue:** CY-04-02 — Multifactor authentication and passkeys  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python factor_bridge.py example.json --as-of 2026-12-13 --fail-on-gaps

The example reports one covered and one missing enrollment; the command
exits 1. Omitting --fail-on-gaps exits 0 for any valid report. Invalid or
unreadable inputs exit 2. Use - instead of the filename for stdin.

## Inputs and output

Provide policies, people and exceptions arrays in one JSON object. Each
policy uses cohort, methods (approved method identifiers) and minimum
(distinct approved method types required). Each person uses id, cohort,
active (boolean), and enrolled (distinct method identifiers).
An exception uses person, approved_by and through, an inclusive date in
YYYY-MM-DD format. IDs match exactly. Exports should use sanitized
identifiers when results leave the rollout team.

The tool reports covered, missing, current exception, expired exception,
and inactive records. Missing or expired records go first in the
deterministic remediation queue. Active exceptions do not count as
coverage or fail the optional gate. A method type is not a device count.
The operator defines accepted methods; the tool does not test sign-in,
evaluate real authenticator strength, or prove MFA policy enforcement.
Limits: 24 MB, 100,000 records per array and 200 methods per list.

Use it for staged enrollment and exception review. Public code lets
identity teams inspect and rerun the rollout logic. Run `python tests.py`,
check SHA256SUMS, and see LICENSE and NOTICE.
