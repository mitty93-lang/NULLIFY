# DisclosureClock v0.1.0

## About
Work through a coordinated vulnerability disclosure queue without exposing the submitted technical material. A product security team can reconcile intake, acknowledgments, triage and closure records against its own response targets. The published tool processes workflow metadata only.

## Quick start
Unzip and run `python disclosureclock.py example.json` with Python 3.9+. The sample acknowledges a case at its two-hour target, flags overdue triage, and sets aside an out-of-sequence closure. Run `python tests.py` to verify.

## Prepare exports
Provide as_of UTC seconds, ack_hours, triage_hours, cases with case/owner/product, and events with event/case/time/phase. Phases advance in order: received, acknowledged, triaged, resolved, disclosure_reviewed. Both target clocks run from intake. At the exact deadline an unfinished item is pending; a recorded completion at that instant is on time. Use opaque IDs; do not include reporter contact details, vulnerability descriptions, proof-of-concept code or payloads. This tool does not test issues, contact reporters, publish advisories or disclose findings.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
