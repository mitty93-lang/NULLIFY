# PlanAnchor v0.1.0

PlanAnchor checks a Terraform JSON plan against your local infrastructure rules
before deployment. Cloud teams can require encrypted storage and backup
retention, block deletion and replacement of protected resources, and surface
settings Terraform cannot resolve before apply. No Terraform provider is
executed and no cloud connection is made by PlanAnchor.

**Catalogue:** CY-10-06 — Infrastructure-as-code and cloud config assurance  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Start here

Requires Python 3.11+ and no add-on packages. Run on the bundled redacted
fixtures after extracting the ZIP:

    python plan_anchor.py example-plan.json example-rules.json

The command reports one failed encryption rule and exits 1. The same rules
check retention and flag deletion or replacement, even when Terraform
creates the new resource before deleting the old one.

For your own plan, export the existing saved Terraform plan with
`terraform show -json YOUR-SAVED-PLAN`, store it privately, and give its
JSON file to PlanAnchor. Terraform JSON plans can contain cleartext
sensitive values. The report includes resource addresses, rule IDs and
status; it does not emit checked property values. Either file can be
replaced with `-` to accept stdin, but not both.

## Rules and outcomes

Provide a JSON object containing a rules array. A rule has a unique id,
Terraform type, path and op. Paths address fields inside a resource's
planned value using slash-separated JSON Pointer syntax; encode slash
as ~1 and tilde as ~0. Operators are exists (null still exists), equals
(type-sensitive), minimum (numeric threshold) and deny_delete (use an
empty path). equals and minimum require a value field. Rules apply to
managed resources of the exact type, regardless of module location.
Delete-only changes evaluate deletion rules, not property value rules.

Findings distinguish failed comparisons, missing fields and unresolved
planned values; rules that never apply appear under unused_rules.
Exit 0 means no findings or unused rules, 1 means the gate found an issue,
and 2 means input or format error. --report-only keeps valid reports at
exit 0. Accepts Terraform JSON plan format 1.x and the standard actions
no-op, read, create, update, delete and both replacement orders. Inputs
are bounded to 24 MB each, with maximum 100,000 changes, 1,000 rules and
500,000 applicable checks per invocation. Split larger exports by
independent workload.

Open source lets reviewers reproduce policy decisions independently and
audit what data enters their CI logs. Run `python tests.py` for
the offline qualification checks; verify bundled files with SHA256SUMS.
See LICENSE and NOTICE for attribution and distribution.
