# ContainmentEvidence v0.1.0

Check saved, already aggregated identity-containment verification records before closing a defensive incident. Exact cutoff, full source coverage and zero unexplained residual activity are checked against an independently pinned realm/revision plan. A missing coverage source cannot be treated as a clean verification. No session, service, account, credential, provider or device is accessed, revoked or changed.

Python 3.10+. Run python workflow.py for a benign synthetic case. With approved local metadata run python containment_evidence.py policy.json snapshot.json --sha256 EXPECTED --as-of YYYY-MM-DDTHH:MMZ [--recheck newer.json]. The fixture defines scope and fields. Upstream authorized source owners compile only opaque IDs, coverage labels, cutoff/check times and count. No individual sessions, actor details, live endpoints, traffic or private identifiers are accepted. Exit 0 matches supplied gates, 1 hold, 2 rejected evidence. A match is not proof of universal revocation. Partial CY-04-06 containment assurance, not detection or execution.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
