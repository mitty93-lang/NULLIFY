# SUARL SOC — Track 2 | v0.2.0

Original design and supplied PowerShell implementation: **Adam Joseph Rivers**, CEO & Founder, Synthicsoft Labs LLC. Engineering revision assistance: ChatGPT.

This separate NULLIFY custom solution is a local Windows endpoint assessment and bounded hardening harness. It retains the original 50-stage SUARL ordering and all 32 original catalogue entries (30 stable and two candidates) as a reference. It does not change EdgeAISuarl.ps1.

## Run on Windows PowerShell 5.1

Keep the script and catalog-reference.json in the same directory. Review the source and run from a trusted, locally controlled directory. No browser hardening, accounts, API keys, downloads or internet connectivity are required.

```powershell
.\SuarlSoc.ps1 -SelfTest
.\SuarlSoc.ps1
.\SuarlSoc.ps1 -Remediate -WhatIf
.\SuarlSoc.ps1 -Remediate
```

The default is read-only with respect to Windows configuration; it writes local evidence to the current user's LocalAppData. Use an elevated shell for more complete observations and explicitly requested remediation on a device you administer. Review the interactive confirmation prompts. Do not apply to a managed endpoint without its administrator's approval. The management-indicator check is deliberately conservative and is not a comprehensive MDM detector.

## Functional improvements

- Native effective Defender, PUA, ASR mode and firewall observations, inventory counts, SMB1, Device Guard, reboot indicators, optional sensor service observations and event-channel metadata.
- Unknown observations never count as passing. ASR audit mode is not counted as block mode; a detected block rule does not mean complete ASR coverage.
- Original registry entries are compared by value and retained as advisory observations, not automatically applied or represented as validated Microsoft policy definitions.
- Opt-in remediation is confined to three built-in local protection settings. No arbitrary code, persistent elevated task, update installation, firewall block injection, network isolation, file deletion or process termination. Existing firewall rules and ASR configurations are retained. No bypass of tamper protection or managed policy.
- Preflight fixtures, re-observation before deployment, explicit failures, fresh effective-state readback after attempted changes, and no automatic retries. No threat attribution from configuration drift.
- Unique cycle folders, complete ordered 50-stage final records, checksum-verified prior evidence for drift comparison, unsigned SHA-256 receipts, no automatic deletion. Local publication stages do not claim public distribution or cryptographic signing.
- No raw event messages, usernames, addresses, secrets or remote telemetry are collected. Reports are local; protect them as operational data.
- No automated system scheduler. Repeat by invoking the script again. No privilege escalation, policy-bypass switches or hidden process execution.

## Scope and qualification

The six required checks cover Defender AV, realtime protection, PUA and the three firewall profiles. Other observations are advisory. Passing that limited set does not establish overall host security. Hotfix count is not patch compliance, channel metadata is not event correlation, sensor service state is not an XDR/NIDS integration, and no external sensor is installed.

Nine in-memory PowerShell fixture checks are included and execute during a cycle or with -SelfTest. Windows runtime qualification, effective policy behavior across editions, and remediation testing remain pending. The publication validation record describes only the static checks actually performed here.

## Methodology and provenance

Original SUARL pipeline: DISCOVER --> OBSERVE --> INGEST --> RESEARCH --> CLASSIFY --> CORRELATE --> HYPOTHESIZE --> MODEL --> SIMULATE --> EXPERIMENT --> BENCHMARK --> ASSESS --> PRIORITIZE --> SPECIFY --> ARCHITECT --> DESIGN --> DEVELOP --> BUILD --> INTEGRATE --> INSTRUMENT --> TEST --> ANALYZE --> DIAGNOSE --> OPTIMIZE --> REMEDIATE --> RETEST --> VERIFY --> VALIDATE --> AUDIT --> REVIEW --> QUALIFY --> VERSION --> DOCUMENT --> PACKAGE --> SIGN AND ATTEST --> PUBLISH --> DISTRIBUTE --> DEPLOY --> VERIFY DELIVERY --> MONITOR --> MEASURE --> DETECT --> DIAGNOSE --> RECOVER --> LEARN --> RETAIN --> RECONCILE --> IMPROVE --> REDISCOVER --> REPEAT.

RIVERS Long Table: https://longtable-a5b628e84c-665382-hub.deed.page/

Source attribution remains Adam Joseph Rivers. Repository and applicable release-specific licensing terms remain authoritative; this revision does not change existing licenses.
