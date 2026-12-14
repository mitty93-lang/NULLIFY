# SmallDesk

Produce one small-office readiness handover from saved endpoint, mail, and SQLite recovery evidence. Run `python small_desk.py --endpoint rollout.json --mail exported-mail.json --restore recovered.sqlite --restore-plan expected-counts.json --owner help-desk`. The fixed bundled tools run locally in isolated Python; no APIs, DNS or devices. Readiness is limited to those three checks. Use authorized local copies and verified configuration exports only. Run `python workflow.py` for a generated complete example. Python 3.11+ with SQLite 3.37+. Exit 0 all passed; 1 one or more held; 2 CLI errors.

Original bundled NULLIFY source: BaselineRollout dac98c620aeead593554e0a27d1b80d79a236d38; RestoreLedger 9942724129114cde481cb4cd20b8206037e55cfe; MailPolicy Lens a4b32b87e02b417120759e2f5c724e96760caf9d. All three copied unchanged from the named public artifacts. See LICENSE and NOTICE. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
