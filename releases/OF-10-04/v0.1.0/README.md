# NamespaceBaseline

Review saved Kubernetes Namespace metadata for exact expected Pod Security Admission enforcement labels. Run `python namespace_baseline.py policy.json saved-namespaces.json`; `python workflow.py` generates an isolated approved and failing example. Pin one expected level and version for each declared namespace. Exit 0 label evidence matched, 1 findings, 2 invalid. Label agreement is not proof admission is enabled or enforced. No cluster access, deploy or scanning. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
