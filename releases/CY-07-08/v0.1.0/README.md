# CacheBoundary v0.1.0

Check edge cache exports before a configuration review. CacheBoundary
compares your approved route classes with an offline export and flags
caching that is not approved, excess TTL, and missing bypass evidence.
It makes no network requests or platform changes.

**Catalogue:** CY-07-08 — CDN and edge security  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python cache_boundary.py example.json --fail-on-issues

The sample shows a route configured to cache despite policy prohibiting
it. Add --fail-on-issues for exit 1 when differences exist. A valid report
otherwise exits 0. Invalid input exits 2. Use - to read stdin.

## Inputs and decisions

Supply expected and observed arrays. Expected rows have id, cache_allowed,
max_ttl (whole seconds), require_auth_bypass, and require_cookie_bypass.
Observed rows have id, cache_enabled, ttl, auth_bypass and cookie_bypass;
setting values may be null if the export cannot establish them.
Normalize vendor-specific semantics upstream. An identifier is an opaque
route class, not a URL. TTL maximums are inclusive. When the observed
cache is disabled, TTL and bypass controls do not affect the finding.
Limits: 16 MB and 50,000 rows per array.

Use it to review a policy export, not to infer the behavior of a live
edge deployment. Public code makes the decision logic auditable. Run
`python tests.py`, verify SHA256SUMS, and see LICENSE and NOTICE.
