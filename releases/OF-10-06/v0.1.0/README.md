# CloudGrantRetest v0.1.0

After a cloud permission cleanup, check whether saved before-and-after inventories show exactly the approved changes. A downgrade from edit to read must remove the old grant, add the approved new grant, and preserve access outside the approved change. Missing coverage or missing independent review cannot serve as proof of remediation.

Run `python CloudGrantRetest.py plan.json before.json accepted.json` with Python 3.10+. Use held.json for residual, new and lost access. The original examples use fictional IDs. Export the same authorized scope twice, normalize permissions to opaque principal, resource and role triples, and supply the separately approved change plan. The observed timestamps must bracket approval and application. This reviews explicitly listed, already resolved grants; it does not imply conditional, inherited or dynamically computed permissions were collected. Exit 0 verified, 1 hold, 2 invalid. Run `python workflow.py` from the extracted package.

Initial offline remediation validation for OF-10-06. No provider API, credentials, access changes or independent attestation. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
