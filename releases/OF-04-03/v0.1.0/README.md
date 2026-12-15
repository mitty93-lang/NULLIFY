# IdentityTransitions v0.1.0

Reconcile a saved joiner/mover/leaver batch against an independently approved identity plan. Review overdue missing enablement and expected roles, old roles left behind after a move, and continued access after a departure. A newer corrected capture can verify closure. It never opens an identity provider, contacts people, reads credentials or changes access.

Python 3.10+. Run python workflow.py for a synthetic fixture. Actual use: python identity_transitions.py policy.json snapshot.json --sha256 EXPECTED --as-of YYYY-MM-DD [--recheck newer.json]. The demo defines exact schemas. Use approved local, opaque subject and role IDs only. Scope is versioned by realm and batch. Due date is inclusive as the day when findings are due for review. Pending and scheduled transitions are distinct from complete; exit 0 means no current findings, not that every transition completed. Exit 1 findings, 2 rejected input. Partial OF-04-03 evidence tool, not a managed identity service.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
