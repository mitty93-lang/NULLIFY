# EnrollReview v0.1.0

Compare a saved mobile-device management inventory to independently approved profile and managed-app requirements. Owners see which expected devices lack observations, which report an incorrect profile, and which lack required managed applications. Unknown devices are separate inventory discrepancies; missing evidence is never treated as verified unenrollment.

Run `python EnrollReview.py approved.json accepted.json` with Python 3.10+. Try held.json for a wrong-profile device, one missing observation and an extra device ID. Use opaque inventory IDs and app labels, never device serial numbers, phone numbers, credentials or identities. The examples are fictional; change the population and dates before use. Exit 0 clear, 1 review, 2 invalid. Run `python workflow.py` from clean extraction.

Initial offline inventory and noncompliance reporting for OF-02-04. Does not enroll, wipe, configure, query or control phones. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
