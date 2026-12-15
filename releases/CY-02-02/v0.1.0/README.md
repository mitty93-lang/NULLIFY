# EndpointEvidence v0.1.0

Assess saved Windows Defender and firewall exports offline. This product does not collect from Windows, modify settings, provide endpoint protection, or attest machine identity. It binds saved observations to a host and capture label, evaluates independently pinned control requirements, and verifies a new same-host capture after remediation. One partial pilot for CY-02-02.

Use Python 3.10+ for the core. Optional Microsoft PowerShell 7 normalizes saved metadata only: pwsh -NoProfile -File Normalize-EndpointExport.ps1 -Asset ASSET -Replay saved.json > capture.json. Use the demonstration shapes in powershell_workflow.py. The core uses python endpoint.py baseline.json capture.json --baseline-sha256 PIN --as-of UTC [--recheck later.json]. See FIREWALL-LAYERS.md for comparing effective ActiveStore with advisory RSOP/PersistentStore records. Preserve capture labels and timestamps from your approved acquisition process. A separate trusted party supplies the baseline pin; evidence fields are assertions not identity authentication. Do not publish private exports.

Read-only orchestration was tested in an isolated Linux package with genuine Microsoft PowerShell 7.7.1 and representative fixtures. Native capture is excluded. The CLI returns 0 controls pass, 1 findings, 2 rejected input. Run python workflow.py and python layers_workflow.py. For the optional replay test set PWSH to the executable and NULLIFY_EXPORT to the absolute path of Normalize-EndpointExport.ps1 and run python powershell_workflow.py.

Official semantics: https://learn.microsoft.com/en-us/powershell/module/netsecurity/get-netfirewallprofile and https://learn.microsoft.com/en-us/powershell/module/netsecurity/set-netfirewallprofile .

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE, NOTICE and AUTHORS.
