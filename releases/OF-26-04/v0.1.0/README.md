# OemLifecycle v0.1.0

Review an OEM security handoff before taking support ownership. Check that every expected model and support channel has the correct revision, owner, minimum remaining support term and recent successful recovery evidence. The tool reads local receipt records; it does not prove recovery occurred, install firmware, contact hardware or decide contractual obligations.

Python 3.10+. Run python workflow.py for an original synthetic demonstration. Use python oem_lifecycle.py plan.json handoff.json --plan-sha256 EXPECTED --as-of YYYY-MM-DD [--recheck corrected.json]. The fixture defines exact schemas. Use opaque model/channel IDs and obtain the pinned plan from the approval owner independently. A listed support-through date is inclusive; minimum remaining days compare calendar dates. Corrected evidence can be rechecked, but identical rechecks cannot qualify. Exit 0 all required variants pass these checks; 1 follow-up; 2 malformed evidence. Partial OF-26-04 evidence handoff, no hardware coverage claimed.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
