# FirmwareAssessment v0.1.0

Review four saved firmware evidence controls against separately approved, pinned baseline evidence. The workflow can distinguish stale, missing, wrong-device and changed evidence; it routes exceptions to named opaque owners, detects revoked or superseded baselines, and confirms fresh retest closure without erasing original findings.

Run on Python 3.10+. First normalize approved local exports: python collector.py --exports PATH --device OPAQUE_ID --source ACQUISITION_ROLE --recorded-on YYYY-MM-DD > observation.json. The fixed files are SecureBoot and SetupMode with the EFI global GUID suffix, pcr.txt (SHA-256 PCRs 0,2,4,7), inventory.json (fwupd Devices array), and firmware.bin (authorized comparable capture, 64 MiB maximum). Missing inputs are preserved as missing rather than synthesized. No native acquisition mode is included. Keep original exports local and use opaque IDs.

Use the supplied baseline and observation examples for JSON format. Run python firmware_assessment.py baseline.json observation.json --baseline-sha256 EXPECTED --as-of YYYY-MM-DD, obtaining the baseline pin and role independently. For approval or remediation handoff see BASELINE-LIFECYCLE.md: separate pinned current lifecycle register, exact baseline, saved initial observation and optional newer retest. A local operator must establish evidence origin, approval identity, approved collection method and retention rules. No hash proves a live device is trusted or a person authorized a baseline.

Run python tests.py, python workflow.py, python collector_workflow.py, and python lifecycle_workflow.py; all supplied test data are synthetic. The package neither reads hardware directly nor modifies firmware, performs attestation, or claims real-host qualification. This is a partial OF-01-01 saved-evidence assessment; CY-01-01 supported-host acquisition is not complete.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE, NOTICE and AUTHORS.
