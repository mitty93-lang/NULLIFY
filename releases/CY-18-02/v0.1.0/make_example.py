# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Write a benign two-tensor demonstration file to a new path."""
import argparse
import json
import sys
from tensor_inventory import CREDIT

if __name__ == "__main__":
    print(CREDIT, file=sys.stderr)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    args = parser.parse_args()
    doc = {"vector": {"dtype": "U8", "shape": [3], "data_offsets": [0, 3]},
           "scalar": {"dtype": "I16", "shape": [], "data_offsets": [3, 5]},
           "__metadata__": {"example": "inert fixture"}}
    header = json.dumps(doc, separators=(",", ":")).encode()
    with open(args.path, "xb") as f:
        f.write(len(header).to_bytes(8, "little") + header + bytes(5))
