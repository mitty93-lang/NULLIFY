# VendorCallback v0.1.0

## About
Find saved vendor payment-change requests that warrant a callback using contact details already on file. The offline comparison uses an independently maintained registry; it does not authenticate email or approve a payment. Public source and tests make its rules inspectable.

## Quick start
Unzip and run `python vendorcallback.py example.json` with Python 3.9+. The sample reports an unregistered reply domain, changed destination, and differing reply domain.

## Input and output
Registry rows have vendor, domains, destination. Request rows have request, vendor, sender, reply, destination. Use opaque destination IDs instead of bank details. ASCII DNS names are case-insensitive and exact: approve subdomains explicitly. Output lists request IDs and signals only, and counts requests to review. Exit 2 means invalid input. Run `python tests.py` to reproduce verification.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
