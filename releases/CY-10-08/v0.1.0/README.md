# ConsentRoster v0.1.0

## About
Compare saved application grants against approved scope records and SaaS tenant health. Cloud access review teams can find unapproved apps, extra permission scopes, expired approval and missing tenant evidence without connecting to an identity provider. The published source and tests make that reconciliation repeatable.

## Quick start
Unzip and run `python consentroster.py example.json` with Python 3.9+. The sample reports an extra scope and expired approval on one tenant and an unregistered tenant on another. Run `python tests.py` to verify.

## Connect the evidence
Provide as_of (YYYY-MM-DD), posture (a saved SaaSCensus CY-10-07 report from that date), policy (tenant/app/scopes/review_expires), and grant metadata (id/tenant/app/scopes/active). Scope IDs match exactly; no patterns are interpreted. Input never requires tokens, secrets, permission payloads or user identifiers. Output includes counts rather than scope names and keeps unknowns separate from existing approval mismatches. A grant in an unready tenant is a review item, not proof of abuse. The tool does not make policy or revoke access.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
