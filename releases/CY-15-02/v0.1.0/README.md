# NULLIFY Evidence Transfer Bundle v0.1.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Development assistance: Clueweld (ChatGPT). Catalogue objective CY-15-02.

Copy a manually selected evidence set into a deterministic transfer ZIP. The archive contains unchanged bytes under opaque IDs and a manifest with the case, declared preparer, intended recipient, UTC timestamp, file lengths and SHA-256 digests. Verify the archive in place without extracting evidence.

```sh
python evidence_bundle.py build . example-plan.json case-example.zip
python evidence_bundle.py verify case-example.zip
python -m unittest -v
python package.py
```

Run from this release directory with Python 3.10+. Use an input directory you control and explicitly list files in the JSON plan. The example demonstrates its required fields. Source paths must be relative with simple ASCII names; links and special files are rejected. The tool supports up to 128 files and 64 MiB of evidence. The output filesystem must support hard links to publish the verified ZIP without replacing an existing file. Use the `archive_sha256` returned by build as `--expected-sha256` at receipt, and share that digest through an independent trusted channel.

The archive is **not encrypted** and its custody fields are user-supplied. A self-consistent manifest alone does not authenticate sender, time or contents. The tool does not record later custody events. Use a controlled transport and do not bundle credentials. Exit 0 returns a JSON receipt, and exit 2 rejects invalid input or a failed check. Attribution goes to stderr.

[License](LICENSE) · [Notices](NOTICE) · [Test evidence](TEST-RESULTS.txt)
