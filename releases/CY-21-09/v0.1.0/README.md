# InteropCompare v0.1.0

## About
Check whether two defensive evidence exporters agree after a format or vendor migration. Controls engineers can compare a CSV feed and a JSON export under an explicit typed contract without printing differing cell values. Public fixtures make interoperability checks repeatable.

## Quick start
Unzip and run `python interopcompare.py example-contract.json example.csv example-export.json` with Python 3.9+. The sample conforms even though the formats spell an instant, a boolean, an integer and a decimal differently. Run `python tests.py` for the fixture plus malformed and divergent input cases.

## Prepare a comparison
The contract has key and fields. Each field specifies name, csv and json label, type (text, integer, decimal, boolean, instant), and nullable. Use an opaque required text key. JSON records use string atoms except nullable fields may use null; CSV treats an empty nullable cell as null. Instants carry explicit offsets. Text compares after trimming and NFC normalization; decimals compare exactly, not as binary floats. Unmapped fields are ignored by design. Reports include opaque differing IDs and field names only. The command exits 0 for equivalent mapped records, 1 for differences, 2 for malformed or oversized inputs.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
