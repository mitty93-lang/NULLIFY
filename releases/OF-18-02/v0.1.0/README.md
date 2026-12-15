# GatewayPolicy v0.1.0

Review a saved AI gateway rollout against an independently pinned model-access and data handling policy. Find unapproved rules, access changes, missing controls, content logging or unsafe defaults before deployment. This tool does not contact models, read their prompts, execute policies, configure a gateway, or prove runtime enforcement.

Python 3.10+. Run python workflow.py for a synthetic example. Use python gateway_policy.py approval.json snapshot.json --sha256 EXPECTED [--recheck corrected.json]. The example documents exact fields. Save both the independent approved policy and the gateway owner's normalized effective rule export. The release expects exact team/model/class keys, classes public/internal/restricted, access allow/deny and logging off/metadata/content. Wildcards, overlapping priorities, output retention and provider behavior are not modeled. Default deny and metadata-only logging are mandatory in this pilot; the reviewed approval cannot include content logging. Give approved exact rules an opaque release revision and keep real scope metadata local.

Exit 0 matches stated gate, 1 hold, 2 malformed/wrong scope. Partial OF-18-02 deployment review, not a deployment product.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
