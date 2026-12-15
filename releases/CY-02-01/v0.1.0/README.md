# SignatureReadiness v0.1.0

Review saved Microsoft Defender update and scan evidence before an endpoint is put into service. Compare engine and intelligence versions numerically against independently approved floors, and check capture, intelligence update and scan ages. A fresh same-endpoint retest identifies resolved findings. No device contact, scans, updates or policy changes.

Python 3.10+. Run python workflow.py for the synthetic workflow. Actual use: python signature_readiness.py policy.json capture.json --sha256 EXPECTED --as-of UTC [--recheck newer.json]. Use UTC minute timestamps and set unreported values to JSON null. The fixture defines field names. Use an authorized local export of Get-MpComputerStatus and keep private identifiers separate from the opaque host label. A matching record does not prove real-time protection or detection capability. This extends antivirus-readiness evidence, distinct from the CY-02-02 firewall and runtime policy workflow.

Exit 0 ready within these bounds, 1 findings, 2 invalid evidence. Microsoft field reference: https://learn.microsoft.com/powershell/module/defender/get-mpcomputerstatus
Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
