# SupportHorizon v0.1.0

Find installed defensive tools that do not match saved support commitments, or whose support will soon end. Match exact tool/channel and numeric version range. This does not check with providers, authorize a purchase, supply commercial support, interpret legal terms, or run or update software.

Python 3.10+. Run python workflow.py for a synthetic test. For approved local exports run python support_horizon.py plan.json installed.json --sha256 EXPECTED --as-of YYYY-MM-DD. Obtain the exact plan pin independently. The example defines the schemas. Version ranges are lower-inclusive and upper-exclusive; prerelease/build suffixes are unsupported and overlapping ranges rejected. Supported-through date is inclusive. Unknown or soon-ending coverage produces follow-up; after correction use a newer verified local inventory and rerun. Keep commitments and asset IDs opaque. Exit 0 no follow-up in supplied data, 1 review, 2 rejected. Partial CY-26-06.
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
