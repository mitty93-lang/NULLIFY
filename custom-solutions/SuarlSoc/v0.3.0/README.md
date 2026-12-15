# NULLIFY SUARL Home Defense — v0.3.0

**Creator and original project architect:** Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: ChatGPT.

A Windows 10/11 Home-oriented local security operations monitor with an approachable dashboard, native endpoint protection observations, normalized SIEM events, defensive IDS signals, cross-source alert correlation, rules and guided response playbooks. It extends, rather than replaces, the versioned [50-stage SUARL SOC](../v0.2.0/README.md).

## Start

Download this entire directory and keep the script and rules.json together. Review the source. Open Windows PowerShell 5.1 in that directory. No account, API key, separate runtime, cloud service or network listener is required.

```powershell
.\Start-SuarlHome.ps1 -OpenDashboard
```

A local dashboard opens after the first completed cycle. It refreshes every 30 seconds. Keep the console running; Ctrl+C stops the monitor. Windows sleep pauses monitoring. If script execution is restricted, use your normal authorized PowerShell execution policy; do not bypass organizational restrictions.

Optional commands:

```powershell
.\Start-SuarlHome.ps1 -SelfTest
.\Start-SuarlHome.ps1 -Once -OpenDashboard
.\Start-SuarlHome.ps1 -InstallAtLogon
.\Start-SuarlHome.ps1 -RemoveLogonTask
.\Start-SuarlHome.ps1 -OpenDashboard -EvePath 'C:\path\to\eve.json'
```

The opt-in logon task runs as the current user at limited privilege, not SYSTEM; it starts after logon and is not a boot-time service. It is registered only on explicit request, does not overwrite an existing task, and uses the default audit configuration. The task's registration is not proof that it is running; confirm dashboard freshness. Some Security-channel events require an elevated or appropriately permitted account. To allow the three built-in protection repairs on a personally administered, unmanaged device, explicitly start an administrator console and run ` .\Start-SuarlHome.ps1 -OpenDashboard -AutoProtect `. This requests local Defender realtime, PUA and firewall enablement only, when a freshly observed setting is off, with readback and a one-hour attempt cooldown. No ASR changes, arbitrary command execution, security bypass, third-party targeting, process termination, network isolation, deletion or automatic patch installation. Management indicators conservatively inhibit repair and do not establish all management states.

## Dashboard

Home overview: protection state, unknown observations, retained alerts, ordinary-language response guidance and sensor availability. Advanced SOC: rules, thresholds, normalized event references, correlated alerts, action journal, connection counts, ASR block-rule count, signature age, and optional agent service observations. Stale data is visibly labeled. Local HTML requires no web server or internet connection.

## Capabilities and evidence boundaries

- Endpoint: built-in Defender and Windows Firewall provide native protection independently. This monitor observes effective states, not just registry key presence.
- SIEM: time-windowed collection from Defender Operational, Security and System logs; provider filtering, bounded collection, deduplication, local retention, evidence references.
- IDS: consumes native ASR, Defender network protection, authentication and filtering-platform signals. No auditing policies are changed. No events is not proof that the corresponding audit category is enabled.
- NIDS: optional read-only local Suricata EVE JSON alert adapter, not a bundled packet inspection engine. The external sensor must already be installed, configured and producing alerts.
- XDR-style correlation: independent endpoint and network alert co-occurrence plus single-source rules, not causal attribution or a commercial XDR replacement.
- Rules: 12 declarative rules; each match group must reach its threshold within its time window. Rules cannot execute commands. Playbooks are human-readable guidance. Limited protection restoration is independent of event contents.
- Retention: up to 3,000 events within 24 hours, 300 alerts and 100 actions within seven days. State and dashboard are replaced atomically with one prior backup. Local time-window backfill capped at one hour; collection caps and source errors are exposed. This is a rolling monitor, not a forensic archive. A missing, truncated or unavailable sensor leaves gaps.
- No raw event message bodies, IP addresses, account names, passwords or remote telemetry collected. Source records remain in their original Windows logs or EVE file. Local data still merits privacy protection. Single-instance file lock.
- No unrestricted automated response, driver, packet capture, EDR kernel sensor, antivirus replacement, signed installer or military certification is claimed. Continuous operation requires a running awake computer and sufficient permissions.

## SUARL continuity

Use the retained v0.2.0 50-stage assessment for deeper structured configuration evidence. This v0.3.0 monitoring track produces measurable operational observations and preserves existing releases. Qualification, optimization and engineering improvements remain separate versioned activities; a monitoring poll is not a new R&D release.

RIVERS Long Table: https://longtable-a5b628e84c-665382-hub.deed.page/

## References

- Microsoft Defender event IDs: https://learn.microsoft.com/en-us/defender-endpoint/troubleshoot-microsoft-defender-antivirus
- ASR events: https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction-windows-events
- WFP auditing: https://learn.microsoft.com/en-us/windows/win32/fwp/auditing-and-logging
- Windows sign-in failure event: https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625
- Windows event sets: https://learn.microsoft.com/en-us/azure/sentinel/windows-security-event-id-reference
- Suricata EVE alert format: https://docs.suricata.io/en/suricata-7.0.15/output/eve/eve-json-format.html

## Qualification

Nine PowerShell fixture tests are provided. The accompanying validation receipt reports executed portable rule-model and source-structure checks separately from Windows runtime qualification. No Windows runtime test or production security assessment has yet been completed.
