# IntegrationWaves v0.1.0

Turn approved cyber due-diligence tasks and saved independent reviews into sequenced integration work. Tasks with stale, missing or owner-self-reviewed evidence stay held; their successors stay held as well. A ready wave indicates sequencing in this evidence set, not deal approval or automatic execution.

Python 3.10+. Run python workflow.py for a synthetic case. Use python integration_waves.py plan.json evidence.json --sha256 INDEPENDENT_PLAN_PIN --as-of YYYY-MM-DD with your approved local metadata. The demonstration defines exact schemas. Plan all prerequisites with opaque identifiers, owners, and maximum evidence age. Supply a separate independent review with opaque receipt ID and program revision. Circular prerequisite sets are invalid. Correct the actual evidence and rerun rather than waiving missing reviews. Output is local; do not export deal terms, identities, personally identifying details, or vulnerabilities. Exit 0 wave planning possible, 1 hold, 2 invalid evidence. Partial OF-20-06; no legal, financial or purchase decision.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
