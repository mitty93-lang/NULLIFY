# EnrollmentProof

Check saved workforce enrollment and recovery exercise evidence per application. Run `python enrollment_proof.py evidence.json` or `python workflow.py` for the exact format and demonstrations. A receipt is expected only for users and applications declared in your approved rollout. Keep identities opaque; the input must not include passwords, MFA secrets, recovery codes, or tokens. The program never connects to an identity provider or changes access. Exit 0 clear, 1 holds, 2 invalid. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
