# PolicyPulse v0.1.0

Turn saved AI policy events into an exception-budget and handoff report. The report highlights policy exceptions above budget and blocked or exceptional events without a handoff to the designated team. It never reads prompts, connects to models or sends alerts.

Run `python policy_pulse.py example.json` with Python 3.10+. Replace the demonstration JSON with your own approved local metadata. Specify `end` as a UTC calendar date and `days` as a 1–366-day interval ending on that date, inclusive. Supply `policies` rows (policy, owner, budget) and `events` rows (event, policy, date, result, handoff). Result is allowed, blocked, or exception. Handoff is a team ID or null. Use opaque IDs; dates are YYYY-MM-DD, and future dates or unknown policies are invalid. Older records are counted as excluded. Report groups include zero-event policies, but zero observed records do not establish monitoring completeness.

Exit 0: no exceptions above budget or incorrect/missing handoffs in the supplied window; 1: findings; 2: malformed input. Real outputs stay local.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
