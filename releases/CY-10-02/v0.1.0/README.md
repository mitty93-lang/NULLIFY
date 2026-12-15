# WorkloadSeal 0.1.0

Check saved staging evidence before admitting a cloud workload. This pilot verifies an independently pinned approval list, the stated image digest, deployment sequence floor, inventory freshness and the exact dependency inventory. It returns an owner and actionable hold findings. It does not pull or run images, change deployments, scan registries or prove that an exporter was authentic.

Python 3.10+. Run python workflow.py for the synthetic clean fixture. To assess trusted local records call python workload_seal.py policy.json staging.json --policy-sha256 EXPECTED --as-of YYYY-MM-DD. The fixture defines JSON fields. Supply a complete inventory from your approved release and assessment tooling; use opaque identifiers, lowercase SHA-256 and strictly monotone release sequence numbers from your release ledger, not lexicographic version sorting. The independently supplied policy hash is for the exact policy bytes. Inactive old approvals may remain listed, but the configured release floor cannot be bypassed. Repeat with a fresh staging export after correcting findings. Exit 0 matches, 1 hold, 2 invalid evidence. Authentication and runtime protection are outside this saved-export pilot.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
