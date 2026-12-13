# NULLIFY Recovery Run Sheet v0.1.0

Convert recovery tasks, durations, prerequisites and approval holds into a runnable team handoff. The output lists earliest dependency-based start and finish offsets, one longest currently schedulable path, and blocked tasks with their immediate blockers.

```sh
python recovery_sheet.py example-recovery.json > sheet.json
python -m unittest -q
```

Supply the schema shown in the example. Each task needs an opaque `id` and `owner`, integer `minutes`, `gate` (`ready` or `hold`), and `depends_on` IDs. Minute zero is the operator's planned start. Independent branches can overlap; the tool does not allocate people, reserve infrastructure, verify backups, grant approval or execute recovery. Its horizon is a dependency-only estimate for the schedulable work, not a promised recovery time. Holds propagate only to dependent tasks. Review and rerun the sheet as evidence or incident-command approvals change.

The tool rejects duplicate, self or unknown prerequisites, cycles, and unexpected fields. It accepts up to 5,000 tasks, up to 64 prerequisites per task, and a 2 MiB input. It runs offline on Python 3.10+. Catalogue capability: OF-15-04, Ransomware incident recovery. Design source: [CISA StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide), which informs dependency-aware recovery planning. This package includes fictional tasks and no CISA text or software.

Created by Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT). License: LicenseRef-NULLIFY-Attribution-1.0.
