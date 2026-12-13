# PolicyLine v0.1.0

Find security policies that are overdue for review or depend on retired,
unowned, or unknown controls. PolicyLine checks your policy register and
control register offline, leaving both unchanged.

**Catalogue:** CY-16-02 — Security policy and control management  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python policy_line.py example.json --as-of 2026-12-13 --fail-on-issues

The example reports retired, unknown, and unowned control references.
Exit 1 means the optional gate found issues; exit 2 means invalid inputs.
A valid report without the gate exits 0. Use - as the source to read stdin.

## Inputs and results

Provide policies and controls arrays. Policies have id, owner (a stable
label or null), next_review (YYYY-MM-DD) and controls (IDs). Controls have
id, state (active or retired) and owner. IDs and dates must be exact.
A review stays current on its due date and becomes overdue the next day.
Unknown links, missing control links and unreferenced active controls
are reported explicitly. Duplicate keys and IDs reject the input.
Limits: 16 MB, 30,000 entries per array and 500 control links per policy.

Use it before formal reviews and during ownership transitions. It checks
the registers, not whether a control is effective in practice. Public
code lets teams reproduce the handoff. Run `python tests.py`, check
SHA256SUMS and see LICENSE and NOTICE.
