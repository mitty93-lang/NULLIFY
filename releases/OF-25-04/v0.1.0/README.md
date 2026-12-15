# AdvisoryMerge v0.1.0

Prepare a local candidate for human review once every required sector has approved the exact advisory revision and the embargo has ended. A stale or withdrawn approval blocks the candidate; the candidate contains only an approved topic, highest recorded severity and aggregate count. This software never sends, publishes or drafts event details.

Python 3.10+. Run python workflow.py for a synthetic example. Actual use: python advisory_merge.py plan.json decisions.json --sha256 EXPECTED --as-of YYYY-MM-DDTHH:MMZ. The fixture defines the supported schemas. Use verified locally exported decisions, opaque sector/liaison/jurisdiction IDs, an independently obtained exact plan checksum, and UTC minutes. This checks the supplied policy and evidence, not whether a reviewer actually had authority or what law requires. Keep operational details separate, and rerun after approvals change rather than overriding a hold. Exit 0 candidate available for human review, 1 held, 2 invalid scope or evidence. Partial OF-25-04 cooperation workflow.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
