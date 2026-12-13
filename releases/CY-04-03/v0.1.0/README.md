# RoleSeparation v0.1.0

Find people or service identities that hold two roles your policy keeps
separate. RoleSeparation compares local entitlement exports with declared
business-role rules and time-bounded exceptions. It never signs in or
changes access.

**Catalogue:** CY-04-03 — Identity governance and administration  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python role_separation.py example.json --as-of 2026-12-13

The example finds a principal that can both submit and approve in one
team. Exit 1 indicates an unexcepted or expired conflict. Add
--report-only for exit 0 on valid reports. Invalid input exits 2; use
- as filename to read stdin.

## Input and decisions

Supply assignments, rules and exceptions arrays. Assignment rows contain
principal, scope and role. Rule rows contain id, left_role and right_role.
Each exception has principal, scope, rule_id, through (YYYY-MM-DD,
inclusive), and approved_by. Labels match exactly. Inherited group
membership must be normalized upstream. A conflict exists only when one
principal holds both roles in the same scope. An exception applies to
that exact combination; review its authority separately. Unneeded
exceptions are listed outside the gate.

Limits: 16 MB, 100,000 assignments, 5,000 rules, 100,000 exceptions and
two million role-rule joins. Keep opaque principal labels and authorize
report recipients. Public code lets identity teams audit each decision.
Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
