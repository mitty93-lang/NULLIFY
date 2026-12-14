# BoundaryCanvas v0.1.0

## About
Turn a declared data-flow design into a trust-boundary diagram and review worksheet. Security architects and service owners can trace proposed information transfers, find missing service owners or boundary approval, and separately flag restricted data headed outside. The code and tests reveal how the diagram is built.

## Quick start
Unzip and run `python boundarycanvas.py example.json` with Python 3.9+ for the review JSON. For diagram source, run `python boundarycanvas.py example.json --format dot > design.dot`. The example shows two zones and flags the restricted external transfer. An optional local Graphviz viewer can render the DOT; it is not required by this software.

## Prepare the design
Supply zones with id and kind (external, shared, restricted); services with id, zone and owner (or null); and flows with id, source, target, data_class, purpose and approval (or null). Use opaque labels, not real hosts, public addresses, credentials, secrets or configuration files. Flows are fully declared and directed. The tool generates only a convenient design diagram and review cues; it does not discover services, calculate intrusion paths, run Graphviz, or change infrastructure. Run `python tests.py` to reproduce qualification.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
