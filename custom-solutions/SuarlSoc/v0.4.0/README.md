# NULLIFY SUARL Home Defense v0.4.0 — Integrated Evidence

Original project architect: **Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Engineering assistance: ChatGPT.

This release extends the native [v0.3.0 Windows monitor](../v0.3.0/README.md) and preserves the [50-stage v0.2.0 assessment](../v0.2.0/README.md).

## Start

Obtain the complete v0.4.0 directory, including vendor subdirectories, and review its source. In Windows PowerShell 5.1:

    .\Start-SuarlHome.ps1 -OpenDashboard

A standard-user monitor uses an existing Python interpreter on PATH if available; the evidence adapter needs Python 3.10+ with standard library only. Windows Store aliases are not used. Nothing is downloaded. An administrator monitor requires a deliberately specified trusted interpreter, e.g. -PortfolioPython 'C:\Path\To\python.exe'. The native monitor continues if the evidence adapter is unavailable. For explicit offline evidence, add -PortfolioEvidence 'C:\Path\To\Evidence'. See v0.3.0 for monitor startup, audit scope, optional logon task, and opt-in bounded native protection repairs. Ctrl+C stops the foreground monitor.

## Integrated components

- SENTINEL Local Assessment Findings: evaluates seven native monitor protection observations with the original typed evaluator on each portfolio pass. Missing data remains missing.
- NULLIFY File Integrity Monitor: original comparison of supplied baseline and current JSON snapshots, not an autonomous filesystem scan.
- SENTINEL SARIF Findings Merger: original parser and merger of two local reports for the same project layout, not a scanner.
- DeepThan0sSnap ContractDiff: supported JSON Schema contract comparisons in both directions.
- TheRiversEra DriftGate: original numerical analysis of supplied paired timestamp evidence, not a live clock correction.

Each component's original code, LICENSE, NOTICE and source attribution are preserved. UPSTREAM.json pins upstream Git commits and exact Git blob IDs. The adapter verifies these IDs before importing fixed code paths; the trusted release copy remains the trust anchor.

## Optional evidence directory

- fim-baseline.json + fim-current.json: NULLIFY snapshot schema. See the pinned upstream source README for separate snapshot generation on an approved stable directory.
- source-a.sarif + source-b.sarif: supported SARIF 2.1.0 subset.
- old-contract.json + new-contract.json: supported JSON Schema subset.
- clock-pairs.csv: DriftGate paired clock CSV format.

Each optional input is capped at 256 KiB; clock input is capped at 1,000 rows and 20 segments. Missing pairs and invalid data produce explicit unknown status. Optional results cannot trigger protective changes. The portfolio dashboard links from both native views and exposes expandable details, timestamp and freshness status. The monitor remains local, with bounded history and no network listener.

## SUARL qualification and scope

Run python -B -m unittest -v test_portfolio for the 12 fixture tests against the actual vendored code. The dedicated workflow runs these tests on Windows and Linux and the PowerShell parser/self-tests on Windows. Neither fixture tests nor publication certify production protection. Full live Windows endpoint qualification, boot-time availability, a native packet sensor and comprehensive automatic response remain separate work. StackWeft and TryHardToxin were reviewed; their specialized inputs need appropriate adapters and are not represented as live Windows sensors. The optional existing Suricata adapter retains its v0.3 scope.

RIVERS Long Table: https://longtable-a5b628e84c-665382-hub.deed.page/
