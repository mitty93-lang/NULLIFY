# NoticeGate v0.1.0

Before an OEM release handoff, compare a saved list of components and declared license identifiers with a separately approved product/channel list. Verify exact required attribution file bytes in a local staging folder without opening executable software or following notice-file symlinks.

Linux with Python 3.10+. Run python workflow.py for a synthetic complete handoff. Actual use: python notice_gate.py approval.json export.json notices/ --sha256 EXPECTED. The example defines schemas: approved component version, declared license, opaque approval reference, and flat notice filename-to-SHA-256 mapping. Obtain the plan pin independently. The tool does not interpret licenses, authorize redistribution, identify undisclosed components or replace legal review. Use an approved complete component export; this only checks metadata and selected notice bytes. After resolving mismatches, rerun on the corrected staging folder. Exit 0 approved scope matched, 1 hold, 2 rejected input. Partial CY-26-03 OEM release evidence workflow.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
