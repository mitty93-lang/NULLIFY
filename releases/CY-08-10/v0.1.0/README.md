# SarifPosture v0.1.0

Check saved analysis evidence for one exact build before release. A pinned policy identifies which analyzers must report, the maximum evidence age, and the blocking result threshold. A separate pinned capture binds the staged build and exact report hashes. Failed or missing analyzers never count as a clean run. Repeat the assessment using a fresh independently approved capture after remediation.

Python 3.10+ on Linux. Run python workflow.py for an original synthetic demonstration. For actual use: python sarif_posture.py policy.json capture.json reports/ --policy-sha256 APPROVED_POLICY_PIN --capture-sha256 APPROVED_CAPTURE_PIN --as-of YYYY-MM-DD. The demo defines the input format. Each report is named TOOL.sarif. This deliberately supports a narrow SARIF 2.1.0 profile: one run, one explicit execution status, explicit severity, opaque rule ID and a provenance-preserving stable SHA-256 under partialFingerprints.nullifyFindingId. An approved exporter must create that field and obtain the capture pin; this tool does not infer identity from paths or message text. Duplicate rule/fingerprint results use the highest level. Private messages, paths and payloads are never emitted. The output cannot prove scanner completeness or source authenticity.

Exit 0 pass under supplied evidence, 1 follow-up, 2 rejected evidence. No scanners, builds or source are executed. Reference: https://docs.oasis-open.org/sarif/sarif/v2.1.0/os/sarif-v2.1.0-os.html .
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
