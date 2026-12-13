# RouteRegister v0.1.0

Check whether your API gateway export still matches the routes your team
approved. RouteRegister flags changed exposure, missing owners, unexpected
routes, and declared routes absent from the snapshot. It uses exported
metadata and makes no requests to the routes.

**Catalogue:** CY-07-03 — API discovery and posture  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python route_register.py example.json --fail-on-drift

The example reports a private route observed as public and an observed
route without an owner. With the flag, any drift exits 1. A valid report
without the flag exits 0. Invalid input exits 2. Use - to read stdin.

## Input and results

Provide declared and gateway arrays in a JSON object. Each route record
contains service, method, path, exposure (private, partner or public) and
owner (an identifier or null). Service, uppercase HTTP method and path
are an exact composite key. Normalize template parameter names and
trailing slashes consistently upstream. Supported paths use simple literal
segments or named {parameter} segments; query strings, fragments and
full URLs are not accepted. Duplicate keys in either input reject the
snapshot. Limits: 32 MB and 100,000 routes per array.

The report orders records needing review first. Public > partner > private
is an exposure ordering applied to these declared labels, not proof of
effective enforcement. Unknown or missing routes require checking the
source export before making changes. The tool does not modify a gateway
or test route availability.

Use it before gateway changes and during ownership handoffs. Public code
makes decisions reproducible without publishing private inventory. Run
`python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
