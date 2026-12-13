# PortBaseline v0.1.0

Find switch-port configuration drift before a change review. PortBaseline
compares an offline export with your approved port settings and identifies
added or missing VLANs, differing port mode, MTU or admin state, and
ports missing from either inventory.

**Catalogue:** CY-03-12 — Network configuration assurance  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python port_baseline.py example.json --fail-on-drift

The example reports a missing VLAN 12, added VLAN 21 and changed MTU.
With the flag any drift exits 1; without it a valid report exits 0.
Invalid input exits 2. Use - as filename to read stdin.

## Input and results

Provide baseline and observed arrays. Each row has device, port, mode,
vlans, mtu and admin_up. Supported modes are access, trunk and routed.
Use integer VLANs 1–4094 or inclusive strings such as 10-12. An access
port has one unique VLAN; a routed port has none. Set MTU to a whole
number and admin_up to a JSON boolean. Normalize vendor-specific names
and fields upstream so the exact device/port pair joins correctly.

VLAN order, repeated declarations and shorthand ranges are compared
as sets. Output lists added/missing ranges compactly. Ports with drift
appear first. Inputs are limited to 24 MB and 50,000 rows per array.
The tool does not log into switches, check live traffic or apply changes.

Use it to review a configuration export before or after change windows.
Public code lets network engineers reproduce each drift result. Run
`python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
