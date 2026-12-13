# URLPolicyCheck v0.1.0

Check how a draft web-filter policy would handle a local set of URL
records. URLPolicyCheck evaluates declared domain names and rules
offline. It never follows a URL, resolves DNS, discovers domains, or
connects to a gateway.

**Catalogue:** CY-07-05 — Secure web gateway and content filtering  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python url_policy_check.py example.json

The test URL under example.test matches the subtree block and exits 1.
Invalid or blocked records are counted as holds. Use --report-only
for exit 0 on valid JSON reports, or - as filename for stdin.
Malformed inputs exit 2.

## Inputs and decisions

Supply default (allow or block), rules and requests. Rules contain
host, mode (exact or subtree) and decision. Requests have id and url.
The most specific match wins. An exact host rule wins over its
subtree rule; a subtree rule includes the host and its descendants.
Matching uses whole domain labels. URLs must be HTTP or HTTPS with
ASCII hostnames. Normalize international domains into ASCII IDNA
upstream. Embedded credentials, IP literals and invalid ports are held.

Output contains the request ID, decision and matched policy host only,
not the path, query, fragment, or entire requested URL. The report
does not inspect page content or claim a live gateway enforces the
rules. Limits: 16 MB, 25,000 rules and 100,000 requests.

Use it for proposed rule changes or redacted policy rehearsals. Public
code lets reviewers reproduce each result. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
