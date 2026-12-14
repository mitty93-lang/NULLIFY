# DrillHandoff v0.1.0

## About
Reconcile role acceptance and completion records after a defensive incident-response tabletop. Exercise facilitators can locate handoffs that went to the wrong role, completed late, or never finished. This package covers the after-action record, not any attack simulation.

## Quick start
Unzip and run `python drillhandoff.py example.json` with Python 3.9+. The sample meets the 600-second communications deadline, ignores a wrong-role action, and records the evidence handoff as incomplete. Run `python tests.py` to reproduce checks.

## Input and output
Supply opened (UTC seconds), injects (id, role, deadline_seconds after opening), and actions (id, inject, role, time, kind). Actions must use accepted or completed, and completion requires prior acceptance by the declared role. The output preserves action IDs for follow-up. Same-time actions for an inject are ambiguous and rejected.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
