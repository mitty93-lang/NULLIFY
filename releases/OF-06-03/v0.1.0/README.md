# LearningRoster v0.1.0

Build a follow-up queue from your security-awareness assignment list. LearningRoster uses saved receipts to find overdue modules, obsolete training revisions, and missing required coaching. It does not contact personnel, collect employee details, or run training.

Run `python learning_roster.py example.json` (Python 3.10+). The fixture uses opaque demonstration identifiers. Input: `as_of` date; `cohorts` maps cohort IDs to module IDs and rules (rev, due, coaching); `roster` rows (person, cohort); `receipts` rows (person, module, rev, completed, coached). A coaching date can be null; a present date must be on or after completion. All dates are YYYY-MM-DD, and due dates are inclusive. Supply at most one receipt for each assigned person and module.

Exit 0 no follow-up due, 1 one or more follow-ups, 2 malformed input. Counts distinguish open assignments from completed and follow-up items. Keep live inputs and per-person output local.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
