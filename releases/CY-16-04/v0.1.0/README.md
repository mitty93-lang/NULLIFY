# VendorSpan v0.1.0

See where several critical services rely on the same vendor, even when that
vendor supplies them indirectly. VendorSpan maps a supplied relationship
export offline, with no vendor accounts, Internet access, or tracking.

**Catalogue:** CY-16-04 — Third-party and supply-chain risk  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python vendor_span.py example.json --fail-concentration

The example shows two critical services relying on one direct supplier and
two relying on a shared upstream supplier. It exits 1 with the flag.
Without the flag a valid report exits 0; invalid input exits 2. Use -
as the filename to read stdin.

## Inputs and results

Supply one JSON object containing services, suppliers, links and threshold.
A service has an id, owner and critical (boolean); suppliers is an array
of distinct IDs. Each link has a consumer (service or supplier ID) and
supplier. Threshold is the number of critical services affected by one
supplier that triggers the concentration flag.

Each supplier row shows direct service count, total affected services,
critical services, and whether concentration exceeds or meets threshold.
A service reachable through multiple supplier paths is counted once.
The report separately lists critical services with one direct supplier
and all services with no supplier records. Reports reflect declared
dependencies, not guarantees about failover. Unknown references,
duplicates, and supplier cycles fail validation. Limits: 24 MB, 20,000
services, 10,000 suppliers and 100,000 links.

Use it to prioritize continuity reviews with procurement and service
owners. Published code makes the counting rules and exclusions auditable.
Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
