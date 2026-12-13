# NULLIFY SafeTensors Header Inventory v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-18-02.

This offline tool inventories tensor declarations from explicitly supplied local SafeTensors files and checks the byte layout against each file's size. Use it to compare the names, shapes and data types in delivered model files against a separate trusted inventory before importing the weights. Python 3.10+; standard library only.

```sh
python make_example.py demo.safetensors
python tensor_inventory.py demo.safetensors
python -m unittest -v
```

Pass additional files as positional arguments. JSON goes to stdout; launch credit and errors go to stderr. On failure the command exits with code 2 without writing an inventory. The JSON contains basenames, tensor declarations, relative byte ranges, the count of optional metadata fields, and the SHA-256 of the length prefix and header. It omits metadata keys and values. Tensor names are supplied by the input; review the report before sharing it.

The tool opens regular files and reads only the length prefix and JSON header. It applies per-file and cumulative header limits (8 and 16 MiB), rejects duplicate keys, verifies contiguous byte spans, and checks the declared shapes against the supported byte-aligned data types listed in `WIDTHS`. It supports scalars and empty tensors, a maximum rank of 64, and up to 128 explicitly named files per command. It rejects unknown and sub-byte data types. It never reads the weight bytes or validates numeric values. The header hash is not a whole-file digest or a provenance signature.

Format reference: [SafeTensors upstream format](https://github.com/safetensors/safetensors/blob/93e3815fbad0cc7f4df23e8d9c37c47014da8522/README.md#format). No upstream code, weights or training data are included.

License: LicenseRef-NULLIFY-Attribution-1.0. See LICENSE and NOTICE.
