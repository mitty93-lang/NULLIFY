# MergeRoad v0.1.0

MergeRoad gives a security integration office a single dependency-aware roadmap. It shows when a milestone can start, which named team owns it, and which deadlines the proposed staffing cannot meet. It does not collect records, merge systems, or execute the milestones.

## Run it
Use Python 3.10+, no dependencies: `python merge_road.py example.json`. The fictional example has two parallel-ready reviews competing for one owner lane, followed by a verification and retirement handoff. Its roadmap finishes at the boundary after eight workdays; setting security capacity to two finishes in six. Run `python tests.py` to verify the extracted package.

## Prepare real records
Map each owner to its concurrent lane count. List approved milestone IDs, assigned owners, positive workday estimates, deadline boundaries and predecessor IDs. Days start at zero; a two-day job runs from 0 through 1 and finishes at boundary 2. Use opaque IDs for sensitive items. No dates or holiday conversion are performed. Keep the approved source plan and JSON output together; the report pins the exact input bytes with SHA-256.

The planner applies a stable due-date-first list schedule with earliest owner lane allocation and predecessor completion constraints. The output identifies owner-lane waiting separately from predecessor waiting. It does not optimize a global objective; a late job is a finding for this staffing order, not proof no feasible order exists. Exit 0: all scheduled milestones meet their deadline. Exit 1: roadmap emitted with missed deadlines. Exit 2: invalid inputs, including cycles, no usable roadmap.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
