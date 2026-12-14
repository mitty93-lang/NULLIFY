# PolicyDiffGate

Review a proposed firewall policy replacement offline. Prepare one declared expected allow/deny state for every abstract group/service pair. Compare baseline and proposed ordered decisions, catching exposed services and accidental removals. Run `python policy_diff_gate.py before.json after.json expected.json`; `python workflow.py` runs a fully isolated demonstration that generates all three inert snapshots and exercises the exact public CLI. Python 3.10+, no dependencies, networks, addresses or device commands. Policies use first matching rule and implicit deny. Exit 0 proposed policy meets all approved cells; 1 one or more mismatches, 2 invalid input. This abstract review does not model a vendor rule engine.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
