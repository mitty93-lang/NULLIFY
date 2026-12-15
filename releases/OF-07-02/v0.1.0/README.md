# ApiPolicy v0.1.0

Review a saved OpenAPI 3.1 JSON contract against an independently pinned authorization plan. It checks effective operation declarations, inheritance and every alternative: a mandatory scheme must appear in each alternative, and an anonymous branch is an explicit finding. Approved public operations are handled separately. Compare a corrected contract without making a request to an API.

Python 3.10+. Run python workflow.py for a benign synthetic demonstration. Actual review: python api_policy.py policy.json contract.json --policy-sha256 EXPECTED [--recheck corrected.json]. The fixture defines the narrow supported profile. Use unique opaque operation IDs and x-nullify-api-id to bind the API label, with exact object security schemes and declared path operations. Empty policy scheme lists explicitly approve public operations. This tool does not resolve references, evaluate callbacks/webhooks, validate all OpenAPI semantics, inspect role/claim or scope sufficiency, or verify runtime enforcement. It never uses endpoint paths, target URLs, authorization tokens or introspection. Findings output opaque operation IDs and a review reason. Keep operational exports private.

Exit 0 declared policy matches, 1 review, 2 rejected input. Reference: https://spec.openapis.org/oas/v3.1
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
