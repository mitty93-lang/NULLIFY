# NULLIFY Asset Dependency Graph Exporter v0.1.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Development assistance: Clueweld (ChatGPT). Catalogue objective CY-13-09.

Turn a local asset inventory into a directed GraphML file for use in graph editors and inventory documentation. Node attributes carry asset ID, label, owner and declared exposure. Edges carry the declared dependency type and evidence reference. Graph metadata records the source file's SHA-256.

```sh
python dependency_graph.py example-inventory.json > dependencies.graphml
python -m unittest -v
python package.py
```

Python 3.10+, no runtime packages. [Example GraphML](example-inventory.graphml) is included. Tested with [NetworkX read_graphml](https://networkx.org/documentation/stable/reference/readwrite/generated/networkx.readwrite.graphml.read_graphml.html). The JSON input has an `assets` array of records with `id`, `label`, `owner`, and `exposure` (internal, external, partner, or unrecorded), plus a `dependencies` array with `from`, `to`, `relationship`, and `evidence`. Each edge must connect two distinct named assets. Each endpoint pair can have multiple distinct relationship types. File size is capped at 8 MiB, 10,000 nodes, and 100,000 edges.

The exporter maps only what the inventory declares. It does not contact assets or discover paths. The graph retains internal names, so share it with the same audience allowed to see the inventory. Exit 0 writes GraphML to stdout; exit 2 rejects malformed input. Launch attribution and errors go to stderr.

[License](LICENSE) · [Notices](NOTICE) · [Test evidence](TEST-RESULTS.txt)
