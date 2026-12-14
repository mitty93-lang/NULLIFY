# QueueBridge v0.1.0

## About
Turn continuous control and workload identity findings into one proposed operations queue without duplicating already-tracked issues. A responder can see where to create or refresh a ticket, review a recurrent condition, or investigate a finding no longer in the latest reports. The public package exposes the deduplication rules.

## Quick start
Unzip and run `python queuebridge.py example.json` with Python 3.9+. The sample proposes three new actions and one missing-open-ticket review. Use `python tests.py` for package verification.

## Connect upstream tools
Supply dispatch (the saved output of ControlDispatch CY-21-03), renewal (the saved output of WorkloadRenewal CY-04-09), and known (your ticket export as key, ticket, state records). On the first run, keep known empty. Carry each stable key into the ticket you choose to create so later runs can reconcile it. Changing owner, status or days to expiry does not change a finding's key. A missing finding is only a proposal for review, never closure. Keep intact the upstream inputs used to explain issues. QueueBridge does not run playbooks, modify tickets, or connect to systems.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
