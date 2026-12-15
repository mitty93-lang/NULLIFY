# BackupSpan v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Find the longest gap in backup coverage. Input [start,end,list of successful timestamps] in integer time units. Output [duration,left,right]. Earliest tie wins.

Python 3.10+ standard library. PowerShell example from this folder

    '[0, 12, [8, 2, 2]]' | python main.py
    python test.py

Expected JSON output

    [6, 2, 8]

See cases.json for input/output pairs. A null expected result means invalid input and exit code 1. Offline engineering candidate for NULLIFY.
