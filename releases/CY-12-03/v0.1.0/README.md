# NULLIFY Windows Event XML to JSONL v0.1.0 (CY-12-03)

Convert a local Windows event XML export into one JSON record per line for log analysis. The converter streams input, preserves record order and repeated fields, and keeps provider, event ID, record ID, timestamp, channel, computer, system fields and structured payloads. No live collection, network access or modification of event logs.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Requires Python 3.10+. No external dependencies. Try the synthetic export:

```
python event_xml_jsonl.py example.xml --output normalized.jsonl
python -m unittest -v
```

Supply XML with one `Event` root or an `Events` wrapper. For an existing saved EVTX file, see [Microsoft’s wevtutil query options](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil): query the file using `/lf:true /f:xml /e:Events`, and save the result as XML. This converter reads the exported XML, not binary EVTX files. UTF-8 and BOM-marked UTF-16 are accepted. The JSON contains normalized top-level fields and a tree of XML names, attributes, text, and children. Namespace URIs are retained in the tree. Timestamps are preserved as supplied, including precision. DTDs are rejected.

With `--output`, the target must not exist and its filesystem must support hard links (for example, NTFS). Invalid input leaves no output file. Without `--output`, JSONL goes to stdout as records are parsed; check the exit status because a failed parse may already have emitted earlier records. Attribution, the event count and errors go to stderr. Exit 0: conversion completed. Exit 2: conversion failed.
