# CloudRecovery v0.1.0

Reconcile saved cloud incident recovery milestones against independently approved affected resources and their restore objectives. Highlights incomplete evidence, timeline inconsistencies, overdue restoration and validation performed out of order. This tool does not inspect causes, query cloud resources, perform incident response, or contact providers.

Python 3.10+. Run python workflow.py for a synthetic timeline. Actual use: python cloud_recovery.py scope.json events.json --scope-sha256 EXPECTED --as-of YYYY-MM-DDTHH:MMZ. The fixture defines the exact schemas. Record opaque case/resource/receipt IDs and UTC-minute stages: impact, contained, restored and validated. Input order is immaterial, but date chronology is audited. Use independent scope pin and keep raw incident material separately. After verification correct erroneous evidence or import new approved milestones and rerun. No finding means the offered record meets this scope, not that the incident is resolved or evidence authentic.

Exit 0 no findings, 1 unresolved evidence/objective, 2 invalid input. Partial OF-15-08 investigation follow-through.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
