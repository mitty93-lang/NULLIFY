# StoragePosture v0.1.0

Review saved cloud storage configuration against a separately approved inventory. Check explicit public-access blocking at both group and store levels, encryption, audit and capture freshness. It does not contact cloud accounts, test permissions, list objects or mutate settings.

Python 3.10+. Run python workflow.py for a synthetic demonstration. On approved local normalized records use python storage_posture.py approval.json snapshot.json --sha256 EXPECTED --as-of YYYY-MM-DD [--recheck newer.json]. The fixture defines schema. Keep real names/private material separate and use opaque asset IDs. Set yes/no/unknown explicitly. The owner must normalize authoritative effective controls for the provider; the tool deliberately does not calculate provider-specific OR/AND behavior or infer no exposure from one layer. Exit 0 all supplied controls match, 1 review, 2 rejected input. This partial OF-10-01 assessment is not a complete CSPM product.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
