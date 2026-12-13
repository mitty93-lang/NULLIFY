# ExtensionFence v0.1.0

Find browser extensions that have an unapproved version or more permissions
than expected. ExtensionFence checks a local inventory export against
your team's approved combinations. It does not open browser profiles,
read browsing history, or run an extension.

**Catalogue:** CY-07-06 — Enterprise browser and browser security  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python extension_fence.py example.json --fail-on-enabled-findings

The example reports an enabled extension with an unapproved tabs
permission and exits 1. Without the flag, any valid report exits 0.
Invalid input exits 2. Use - as filename to read stdin.

## Input and output

Supply allowlist and installed arrays. Each approved row has browser,
id, version and permissions. Installed rows have those fields plus
device, profile and enabled (boolean). Use exact versions and consistently
normalized permission strings. The comparison uses exact string equality,
not wildcard host pattern containment. List any policy-authorized broader
patterns explicitly upstream. Each device/profile/browser/extension
combination may appear once.

The report counts disabled findings separately by exposing an all-findings
count and enabled-only gate count. Missing approval is reported even if
no permissions were supplied. Limits: 16 MB, 50,000 rows per array and
1,000 permission strings per entry.

Use it for browser fleet reviews and reassess permissions after upgrades.
Public code makes each decision reproducible. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
